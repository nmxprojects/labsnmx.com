package com.nmxlabs.creator;

import android.content.Context;
import android.content.SharedPreferences;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.Set;
import org.json.JSONObject;

/** Everything the app remembers, in its own private storage. */
final class Store {
    private Store() {}
    private static SharedPreferences sp(Context c) { return c.getSharedPreferences("nmx", Context.MODE_PRIVATE); }
    static String get(Context c, String k) { return sp(c).getString(k, ""); }
    static void set(Context c, String k, String v) { sp(c).edit().putString(k, v).apply(); }
    static JSONObject json(Context c, String k) { try { return new JSONObject(get(c, k)); } catch (Exception e) { return new JSONObject(); } }
    static boolean paired(Context c) { return get(c, "token").length() > 0; }

    static synchronized void keys(Context c) {
        if (get(c, "priv").length() > 0) return;
        try { String[] k = Crypt.newKeys(); sp(c).edit().putString("priv", k[0]).putString("pub", k[1]).putString("auth", k[2]).commit(); } catch (Exception e) { /* alerts then come from the 15-minute check */ }
    }
    static void forget(Context c) { sp(c).edit().remove("token").remove("endpoint").remove("vapid").remove("data").remove("shown").apply(); }

    static synchronized Set<String> shown(Context c) { return new LinkedHashSet<String>(Arrays.asList(get(c, "shown").split("\n"))); }
    /** True the first time an id is claimed, so one alert never shows twice whichever way it arrives. */
    static synchronized boolean claim(Context c, String id) {
        if (id == null || id.length() == 0) return true;
        Set<String> s = shown(c);
        if (!s.add(id)) return false;
        String[] a = s.toArray(new String[0]);
        StringBuilder b = new StringBuilder();
        for (int i = Math.max(0, a.length - 200); i < a.length; i++) if (a[i].length() > 0) b.append(b.length() > 0 ? "\n" : "").append(a[i]);
        sp(c).edit().putString("shown", b.toString()).commit();
        return true;
    }

    static byte[] read(InputStream in) throws java.io.IOException {
        try {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] b = new byte[16384];
            int n;
            while ((n = in.read(b)) > 0) o.write(b, 0, n);
            return o.toByteArray();
        } finally { in.close(); }
    }
    static byte[] file(Context c, String name) { try { return read(new FileInputStream(new File(c.getFilesDir(), name))); } catch (Exception e) { return null; } }
    static void file(Context c, String name, byte[] data) throws java.io.IOException {
        File t = new File(c.getFilesDir(), name + ".tmp"), f = new File(c.getFilesDir(), name);
        FileOutputStream o = new FileOutputStream(t);
        try { o.write(data); } finally { o.close(); }
        if (!t.renameTo(f)) throw new java.io.IOException("rename");
    }
}
