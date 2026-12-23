package com.nmxlabs.creator;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;

final class Note {
    static final String CREATOR = "https://labsnmx.com/dashboard/creator/";
    private Note() {}

    static void channels(Context c) {
        NotificationManager m = c.getSystemService(NotificationManager.class);
        m.createNotificationChannel(new NotificationChannel("live", "Went live", NotificationManager.IMPORTANCE_HIGH));
        m.createNotificationChannel(new NotificationChannel("scoop", "Scoops", NotificationManager.IMPORTANCE_HIGH));
        m.createNotificationChannel(new NotificationChannel("press", "In the press", NotificationManager.IMPORTANCE_HIGH));
        m.createNotificationChannel(new NotificationChannel("calendar", "Content calendar", NotificationManager.IMPORTANCE_HIGH));
        m.createNotificationChannel(new NotificationChannel("flywheel", "Flywheel", NotificationManager.IMPORTANCE_DEFAULT));
    }
    static boolean allowed(Context c) { return c.getSystemService(NotificationManager.class).areNotificationsEnabled(); }

    static void show(Context c, String id, String channel, String title, String body, String tab, String source) {
        channels(c);
        int n = (id == null || id.length() == 0 ? title : id).hashCode();
        Intent open = new Intent(c, Main.class).setAction("tab." + tab).putExtra("tab", tab).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        Notification.Builder b = new Notification.Builder(c, channel).setSmallIcon(R.drawable.ic_note).setColor(0xFF5B66A8).setContentTitle(title).setContentText(body)
            .setStyle(new Notification.BigTextStyle().bigText(title.length() > 42 ? title + "\n" + body : body)).setAutoCancel(true).setShowWhen(true)
            .setContentIntent(PendingIntent.getActivity(c, n, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        if ("live".equals(channel) && source != null && source.startsWith("https://")) {                            // tap: the post itself. Share: send the link on.
            b.setContentIntent(web(c, n, source));
            Intent send = new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, body + "\n" + source);
            b.addAction(new Notification.Action.Builder(null, "Share", PendingIntent.getActivity(c, n + 3, Intent.createChooser(send, null).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)).build());
        }
        if ("scoop".equals(channel) || "press".equals(channel)) {
            if (id != null && id.length() > 0) b.addAction(new Notification.Action.Builder(null, "Write it", web(c, n + 1, CREATOR + "#scoop=" + id)).build());
            if (source != null && source.startsWith("https://")) b.addAction(new Notification.Action.Builder(null, "Source", web(c, n + 2, source)).build());
        }
        c.getSystemService(NotificationManager.class).notify(n, b.build());
    }
    private static PendingIntent web(Context c, int n, String url) {
        return PendingIntent.getActivity(c, n, new Intent(Intent.ACTION_VIEW, Uri.parse(url)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }
}
