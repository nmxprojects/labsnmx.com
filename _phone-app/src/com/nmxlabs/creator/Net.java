package com.nmxlabs.creator;

import android.content.Context;
import android.content.pm.PackageInfo;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONObject;

final class Net {
    static final String PAGE = "https://labsnmx.com/dashboard/creator/phone/";
    private Net() {}

    /** The backend's address is written once, in the page; the app reads it from there. */
    static String backend(Context c) {
        Matcher m = Pattern.compile("https://script\\.google\\.com/macros/s/[\\w-]+/exec").matcher(new String(page(c), java.nio.charset.StandardCharsets.UTF_8));
        return m.find() ? m.group() : "";
    }
    static String version(Context c) { try { PackageInfo p = c.getPackageManager().getPackageInfo(c.getPackageName(), 0); return p.versionName; } catch (Exception e) { return "?"; } }

    static JSONObject post(Context c, String... kv) throws Exception {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i + 1 < kv.length; i += 2) b.append(i > 0 ? "&" : "").append(URLEncoder.encode(kv[i], "UTF-8")).append('=').append(URLEncoder.encode(kv[i + 1], "UTF-8"));
        HttpURLConnection h = (HttpURLConnection) new URL(backend(c)).openConnection();
        h.setConnectTimeout(20000); h.setReadTimeout(50000); h.setDoOutput(true); h.setInstanceFollowRedirects(true); h.setRequestMethod("POST");
        h.setRequestProperty("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8");
        OutputStream o = h.getOutputStream();
        try { o.write(b.toString().getBytes("UTF-8")); } finally { o.close(); }
        try { return new JSONObject(new String(Store.read(h.getInputStream()), "UTF-8")); } finally { h.disconnect(); }
    }

    /** The screens: the newest copy we have. The site's copy replaces it quietly, so most updates need no new app. */
    static byte[] page(Context c) {
        byte[] b = version(c).equals(Store.get(c, "pageFor")) ? Store.file(c, "page.html") : null;
        if (b != null && b.length > 5000) return b;
        try { InputStream in = c.getAssets().open("index.html"); return Store.read(in); } catch (Exception e) { return new byte[0]; }
    }
    static boolean refreshPage(Context c) {
        HttpURLConnection h = null;
        try {
            h = (HttpURLConnection) new URL(PAGE).openConnection();
            h.setConnectTimeout(15000); h.setReadTimeout(20000);
            String tag = version(c).equals(Store.get(c, "pageFor")) ? Store.get(c, "pageTag") : "";
            if (tag.length() > 0) h.setRequestProperty("If-None-Match", tag);
            if (h.getResponseCode() != 200) return false;
            byte[] b = Store.read(h.getInputStream());
            String t = new String(b, "UTF-8");
            if (!t.contains("NMXPhoneEvent") || !t.trim().endsWith("</html>")) return false;      // never keep half a page
            boolean changed = !java.util.Arrays.equals(b, page(c));
            Store.file(c, "page.html", b);
            Store.set(c, "pageFor", version(c));
            Store.set(c, "pageTag", h.getHeaderField("ETag") == null ? "" : h.getHeaderField("ETag"));
            return changed;
        } catch (Exception e) { return false; } finally { if (h != null) h.disconnect(); }
    }
}
