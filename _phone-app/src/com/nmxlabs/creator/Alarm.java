package com.nmxlabs.creator;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import java.util.List;

/** Calendar reminders. One alarm at a time: the next one. They work without a connection. */
public class Alarm extends BroadcastReceiver {
    private static final long LATE = 45 * 60000L;

    static void next(Context c) {
        AlarmManager m = c.getSystemService(AlarmManager.class);
        PendingIntent p = PendingIntent.getBroadcast(c, 7, new Intent(c, Alarm.class).setAction("due"), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        m.cancel(p);
        if (!Store.paired(c)) return;
        List<Plan.Item> l = Plan.reminders(Store.json(c, "data"), Store.json(c, "prefs"), System.currentTimeMillis());
        if (!l.isEmpty()) m.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, l.get(0).at, p);
    }

    @Override public void onReceive(Context c, Intent in) {
        if ("due".equals(in.getAction())) {
            long now = System.currentTimeMillis();
            for (Plan.Item i : Plan.reminders(Store.json(c, "data"), Store.json(c, "prefs"), now - LATE)) {
                if (i.at > now + 60000L) break;
                if (Store.claim(c, i.id)) Note.show(c, i.id, i.channel, i.title, i.body, i.tab, i.url);
            }
        } else { Sync.every(c); Push.register(c); }                    // the phone restarted, or the app was updated
        next(c);
    }
}
