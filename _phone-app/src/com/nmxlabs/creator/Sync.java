package com.nmxlabs.creator;

import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;
import org.json.JSONObject;

/** Every 15 minutes (the shortest Android allows), and right after each push: fetch, keep, and show anything missed. */
public class Sync extends JobService {
    static void every(Context c) {
        JobScheduler s = c.getSystemService(JobScheduler.class);
        if (!Store.paired(c)) { s.cancelAll(); return; }
        if (s.getPendingJob(1) == null) s.schedule(new JobInfo.Builder(1, new ComponentName(c, Sync.class)).setPeriodic(15 * 60000L).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPersisted(true).build());
    }
    static void now(Context c) {
        if (Store.paired(c)) c.getSystemService(JobScheduler.class).schedule(new JobInfo.Builder(2, new ComponentName(c, Sync.class)).setMinimumLatency(500).setOverrideDeadline(20000).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).build());
    }

    @Override public boolean onStartJob(final JobParameters p) {
        final Context c = getApplicationContext();
        new Thread(new Runnable() { public void run() { boolean again = false; try { fetch(c); } catch (Exception e) { again = p.getJobId() == 2; } jobFinished(p, again); } }).start();
        return true;
    }
    @Override public boolean onStopJob(JobParameters p) { return p.getJobId() == 2; }

    static void fetch(Context c) throws Exception {
        if (!Store.paired(c)) return;
        JSONObject j = Net.post(c, "action", "phone_sync", "token", Store.get(c, "token"), "ver", Net.version(c), "set", Store.get(c, "prefs").length() > 0 ? Store.get(c, "prefs") : "{}",
            "endpoint", Store.get(c, "endpoint"), "p256dh", Store.get(c, "pub"), "auth", Store.get(c, "auth"));
        if (!j.optBoolean("ok")) {
            if ("unpaired".equals(j.optString("error"))) { Store.forget(c); every(c); Alarm.next(c); Main.tell("state", ""); }
            return;
        }
        keep(c, j);
        if (!j.optBoolean("push")) Push.register(c);
        Main.tell("state", "");
    }
    /** Shows what was missed and sets the next calendar reminder. Used by this job and by the open app. */
    static void keep(Context c, JSONObject j) throws Exception {
        j.put("got", System.currentTimeMillis());
        Store.set(c, "data", j.toString());
        for (Plan.Item i : Plan.missed(j, Store.json(c, "prefs"), Store.shown(c), System.currentTimeMillis())) if (Store.claim(c, i.id)) Note.show(c, i.id, i.channel, i.title, i.body, i.tab, i.url);
        Alarm.next(c);
    }
}
