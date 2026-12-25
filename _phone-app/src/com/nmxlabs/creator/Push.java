package com.nmxlabs.creator;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import org.json.JSONObject;

/** Alerts through Google's push service, addressed with the site's own Web Push key, so no Firebase account is needed. */
public class Push extends BroadcastReceiver {
    private static final String GMS = "com.google.android.gms", KID = "0:nmx";

    static void register(Context c) {
        String key = Store.get(c, "vapid");
        if (key.length() < 80 || !Store.paired(c)) return;
        Store.keys(c);
        try { c.getPackageManager().getPackageInfo(GMS, 0); } catch (Exception e) { return; }          // a phone without Google services uses the 15-minute check
        Intent i = new Intent("com.google.iid.TOKEN_REQUEST").setPackage(GMS)
            .putExtra("scope", "GCM").putExtra("sender", key).putExtra("subscription", key).putExtra("X-subscription", key)
            .putExtra("subtype", "wp:nmx").putExtra("X-subtype", "wp:nmx").putExtra("kid", KID)
            .putExtra("app", PendingIntent.getBroadcast(c, 0, new Intent(), PendingIntent.FLAG_IMMUTABLE));
        c.sendBroadcast(i);
    }

    /** "0:nmx:TOKEN" (our request id comes back in front) or, on some versions, "|ID|1|:TOKEN" or the bare token. */
    static String token(String r) {
        if (r == null) return "";
        if (r.startsWith(KID + ":")) return r.substring(KID.length() + 1);
        int bar = r.indexOf("|:");
        return r.startsWith("|ID|") && bar > 0 ? r.substring(bar + 2) : r;
    }

    @Override public void onReceive(final Context c, Intent in) {
        String a = in.getAction();
        if ("com.google.android.c2dm.intent.REGISTRATION".equals(a)) {
            String t = token(in.getStringExtra("registration_id"));
            if (t.length() < 20) return;
            String e = "https://fcm.googleapis.com/fcm/send/" + t;
            if (!e.equals(Store.get(c, "endpoint"))) { Store.set(c, "endpoint", e); Sync.now(c); Main.tell("state", ""); }
            return;
        }
        if (!"com.google.android.c2dm.intent.RECEIVE".equals(a) || !Store.paired(c)) return;
        try {
            byte[] raw = in.getByteArrayExtra("rawData");
            if (raw != null) {
                JSONObject m = new JSONObject(new String(Crypt.open(raw, Store.get(c, "priv"), Store.get(c, "pub"), Store.get(c, "auth")), "UTF-8"));
                String kind = m.optString("kind"), ref = m.optString("ref");
                if ("live".equals(kind)) {                             // v126: something of ours went live; several at once come as "id,id"
                    boolean first = false;
                    for (String one : ref.split(",")) if (Store.claim(c, one)) first = true;
                    if (first) Note.show(c, ref, "live", m.optString("title", "NMX Creator"), m.optString("body"), "cal", ref.indexOf(',') > 0 ? "" : m.optString("url"));
                } else if (Store.claim(c, ref.length() > 0 ? ref : m.optString("campaign"))) {
                    boolean review = "review".equals(kind);            // v133: stories or topics that wait for a yes or no; a tap opens that list
                    String channel = review || "todo".equals(kind) ? "calendar" : "press".equals(kind) ? "press" : "scoop";
                    Note.show(c, ref, channel, m.optString("title", "NMX Creator"), m.optString("body"), review ? "rev" : "todo".equals(kind) ? "cal" : "scoop", "");
                }
            }
        } catch (Exception e) { /* unreadable: the sync below still finds the story */ }
        Sync.now(c);
        Main.tell("sync", "");
    }
}
