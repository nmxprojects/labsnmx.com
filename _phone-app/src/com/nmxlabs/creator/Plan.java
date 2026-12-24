package com.nmxlabs.creator;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TimeZone;
import org.json.JSONArray;
import org.json.JSONObject;

/** What to say and when, worked out from the last sync. No Android in here, so it can be tested on its own. */
final class Plan {
    static final class Item {
        final String id, channel, title, body, tab, url;
        final long at;
        Item(String id, String channel, long at, String title, String body, String tab, String url) {
            this.id = id; this.channel = channel; this.at = at; this.title = title; this.body = body; this.tab = tab; this.url = url;
        }
    }
    private Plan() {}

    static String day(long ms) { return fmt("yyyy-MM-dd", ms); }
    static String clock(long ms) { return fmt("h:mm a", ms).toLowerCase(Locale.ENGLISH).replace(":00", ""); }
    private static String fmt(String p, long ms) {
        SimpleDateFormat f = new SimpleDateFormat(p, Locale.ENGLISH);
        f.setTimeZone(TimeZone.getTimeZone("Asia/Kolkata"));
        return f.format(new Date(ms));
    }
    static long at(String day, String hm) {
        try {
            SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.ENGLISH);
            f.setTimeZone(TimeZone.getTimeZone("Asia/Kolkata"));
            return f.parse(day + " " + hm).getTime();
        } catch (Exception e) { return 0; }
    }
    static String name(String ch) {
        switch (ch) {
            case "news": return "news story";
            case "blog": return "blog post";
            case "short": return "YouTube Short";
            case "long": return "YouTube video";
            case "reel": return "Instagram Reel";
            case "igpost": return "Instagram post";
            case "linkedin": return "LinkedIn post";
            default: return "post";
        }
    }

    static String liveName(String kind) { return "video".equals(kind) ? "YouTube video" : name(kind); }

    /** Calendar reminders from now on, soonest first. */
    static List<Item> reminders(JSONObject data, JSONObject prefs, long now) {
        List<Item> out = new ArrayList<Item>();
        JSONObject cal = data == null ? null : data.optJSONObject("cal");
        JSONArray slots = cal == null ? null : cal.optJSONArray("slots");
        if (slots == null) return out;
        long early = Math.max(5, prefs.optInt("nudge", 30)) * 60000L;
        for (int d = 0; d < 7; d++) {
            String day = day(now + d * 86400000L);
            StringBuilder list = new StringBuilder();
            int n = 0, k = 0;
            for (int i = 0; i < slots.length(); i++) {
                JSONObject s = slots.optJSONObject(i);
                if (s == null || !day.equals(s.optString("day"))) continue;
                String st = s.optString("status");
                if ("done".equals(st) || "skipped".equals(st)) continue;
                long t = at(day, s.optString("time"));
                if (t == 0) continue;
                boolean todo = "todo".equals(s.optString("ch"));                                       // v130: what he asked Aanya to remind him of
                String job = s.optString("what").length() > 0 ? s.optString("what") : "something to do";
                if (todo) k++; else n++;
                if (list.length() < 150) list.append(list.length() > 0 ? ", " : "").append(clock(t)).append(' ').append(todo ? (job.length() > 40 ? job.substring(0, 39).trim() + "…" : job) : name(s.optString("ch")));
                if (todo) {
                    if (t - 15 * 60000L > now) out.add(new Item(s.optString("id") + "@" + t, "calendar", t - 15 * 60000L, "At " + clock(t) + ": " + job, "You asked Aanya to remind you.", "cal", ""));      // the same name the server's push uses, so it is shown once
                    continue;
                }
                if (prefs.optBoolean("cal", true) && t - early > now) {
                    String what = s.optString("what");
                    out.add(new Item("due|" + s.optString("id"), "calendar", t - early, "At " + clock(t) + ": your " + name(s.optString("ch")),
                        (s.optBoolean("ready", true) ? "" : "No script yet. ") + (what.length() > 0 ? what : "Open the Creator and get it ready."), "cal", ""));
                }
            }
            long b = at(day, prefs.optString("briefAt", "09:00"));
            if (n + k > 0 && prefs.optBoolean("brief", true) && b > now) out.add(new Item("brief|" + day, "calendar", b, "Today: " + (n > 0 ? n + " to publish" : "") + (n > 0 && k > 0 ? ", " : "") + (k > 0 ? k + " to do" : ""), list.toString(), "cal", ""));
        }
        Collections.sort(out, new Comparator<Item>() { public int compare(Item a, Item b) { return Long.compare(a.at, b.at); } });
        return out;
    }

    /** Alerts the server sent that this phone never showed (push asleep or not connected), plus the morning Flywheel. */
    static List<Item> missed(JSONObject data, JSONObject prefs, Set<String> shown, long now) {
        List<Item> out = new ArrayList<Item>();
        JSONArray a = data == null ? null : data.optJSONArray("scoops");
        for (int i = 0; a != null && i < a.length() && out.size() < 3; i++) {
            JSONObject s = a.optJSONObject(i);
            if (s == null || !s.optBoolean("told") || now - s.optLong("seen") > 4 * 3600000L || shown.contains(s.optString("id")) || !"new".equals(s.optString("state", "new"))) continue;
            boolean press = "press".equals(s.optString("level"));
            if (!prefs.optBoolean(press ? "press" : "scoop", true)) continue;
            out.add(new Item(s.optString("id"), press ? "press" : "scoop", now, (press ? "In the press: " : "Scoop: ") + s.optString("title"), s.optString("source") + (press ? " · trace the origin" : ""), "scoop", s.optString("url")));
        }
        JSONArray w = data == null ? null : data.optJSONArray("live");                                             // v126: ours, just published
        for (int i = 0, k = 0; w != null && i < w.length() && k < 3; i++) {
            JSONObject s = w.optJSONObject(i);
            if (s == null || !prefs.optBoolean("live", true) || now - s.optLong("at") > 2 * 3600000L || shown.contains(s.optString("id"))) continue;
            out.add(new Item(s.optString("id"), "live", now, "Your " + liveName(s.optString("kind")) + " is live", s.optString("title"), "cal", s.optString("url")));
            k++;
        }
        JSONObject f = data == null ? null : data.optJSONObject("fly");
        if (f != null && prefs.optBoolean("fly", true)) {
            long run = f.optLong("run");
            String id = "fly|" + day(run);
            JSONArray items = f.optJSONArray("items");
            if (run > 0 && day(run).equals(day(now)) && now - run < 6 * 3600000L && !shown.contains(id) && items != null && items.length() > 0) {
                JSONObject top = items.optJSONObject(0);
                out.add(new Item(id, "flywheel", now, "Flywheel: this morning’s stories are in", top == null ? "" : top.optString("title"), "fly", ""));
            }
        }
        return out;
    }
}
