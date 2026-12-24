package com.nmxlabs.creator;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.provider.Settings;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import org.json.JSONObject;

public class Main extends Activity {
    private static WeakReference<Main> live = new WeakReference<Main>(null);
    private WebView web;
    private boolean ready;
    private final List<String[]> wait = new ArrayList<String[]>();
    private SpeechRecognizer ears;
    private String tongue = "en-IN";

    @SuppressLint({ "SetJavaScriptEnabled", "AddJavascriptInterface" })
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        live = new WeakReference<Main>(this);
        Note.channels(this);
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.page));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100);
        web.addJavascriptInterface(new Bridge(), "NMXPhone");
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                if (!r.isForMainFrame()) return null;
                HashMap<String, String> h = new HashMap<String, String>();
                h.put("Cache-Control", "no-store");
                return new WebResourceResponse("text/html", "utf-8", 200, "OK", h, new ByteArrayInputStream(Net.page(Main.this)));
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { open(r.getUrl().toString()); return true; }     // this window only ever shows our own page
            @Override public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) { recreate(); return true; }
        });
        setContentView(web);
        web.loadUrl(Net.PAGE);
        take(getIntent());
        Sync.every(this); Push.register(this);
        final Context c = getApplicationContext();
        new Thread(new Runnable() { public void run() { Net.refreshPage(c); } }).start();
    }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); setIntent(i); take(i); }
    @Override protected void onResume() { super.onResume(); web.onResume(); event("resume", ""); }
    @Override protected void onPause() { if (ears != null) { deaf("aborted"); } web.onPause(); super.onPause(); }
    @Override protected void onDestroy() { if (live.get() == this) live.clear(); shut(); web.destroy(); super.onDestroy(); }
    /** Back closes the chat or a window of the page first; only then the app. */
    @Override public void onBackPressed() {
        if (!ready) { moveTaskToBack(true); return; }
        web.evaluateJavascript("!!(window.NMXPhoneBack&&NMXPhoneBack())", new ValueCallback<String>() { @Override public void onReceiveValue(String v) { if (!"true".equals(v)) moveTaskToBack(true); } });
    }
    @Override public void onRequestPermissionsResult(int n, String[] p, int[] r) {
        super.onRequestPermissionsResult(n, p, r);
        if (n == 2) { if (r.length > 0 && r[0] == PackageManager.PERMISSION_GRANTED) hear(tongue); else deaf("not-allowed"); return; }
        event("state", "");
    }

    /* Speaking to Aanya (v130). Android's own speech service listens; the words go to the page as they come. Nothing is recorded or kept here. */
    private void hear(String lang) {
        tongue = lang;
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) { requestPermissions(new String[] { Manifest.permission.RECORD_AUDIO }, 2); return; }
        if (!SpeechRecognizer.isRecognitionAvailable(this)) { deaf("none"); return; }
        shut();
        ears = SpeechRecognizer.createSpeechRecognizer(this);
        ears.setRecognitionListener(new RecognitionListener() {
            @Override public void onReadyForSpeech(Bundle b) { event("ear", "on"); }
            @Override public void onBeginningOfSpeech() { }
            @Override public void onRmsChanged(float f) { }
            @Override public void onBufferReceived(byte[] b) { }
            @Override public void onEndOfSpeech() { }
            @Override public void onEvent(int t, Bundle b) { }
            @Override public void onPartialResults(Bundle b) { String s = first(b); if (s.length() > 0) event("heard", s); }
            @Override public void onResults(Bundle b) { String s = first(b); shut(); event("said", s); }
            @Override public void onError(int e) {
                deaf(e == SpeechRecognizer.ERROR_NO_MATCH || e == SpeechRecognizer.ERROR_SPEECH_TIMEOUT ? "no-speech" : e == SpeechRecognizer.ERROR_NETWORK || e == SpeechRecognizer.ERROR_NETWORK_TIMEOUT || e == SpeechRecognizer.ERROR_SERVER ? "network"
                    : e == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS ? "not-allowed" : e == SpeechRecognizer.ERROR_AUDIO ? "audio-capture" : e == SpeechRecognizer.ERROR_RECOGNIZER_BUSY ? "busy" : e == 12 || e == 13 ? "language" : "aborted");      // 12, 13: this phone has no speech in that language
            }
        });
        try {
            ears.startListening(new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE, lang).putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true).putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1));
        } catch (Exception e) { deaf("none"); }
    }
    private static String first(Bundle b) { ArrayList<String> l = b == null ? null : b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION); return l == null || l.isEmpty() || l.get(0) == null ? "" : l.get(0); }
    private void deaf(String why) { shut(); event("deaf", why); }
    private void shut() { if (ears != null) { try { ears.destroy(); } catch (Exception e) { /* already gone */ } ears = null; } }

    private void take(Intent i) {
        if (i == null) return;
        if (Intent.ACTION_SEND.equals(i.getAction())) {
            String t = i.getStringExtra(Intent.EXTRA_TEXT), h = i.getStringExtra(Intent.EXTRA_SUBJECT);
            if (t != null) event("shared", (h != null && !t.contains(h) ? h + " " : "") + t);
        } else if (i.getData() != null && "nmxcreator".equals(i.getData().getScheme())) {
            String code = i.getData().isHierarchical() ? i.getData().getQueryParameter("c") : null;
            if (code != null) event("code", code);
        } else if (i.getStringExtra("tab") != null) event("tab", i.getStringExtra("tab"));
        i.setAction(Intent.ACTION_MAIN); i.setData(null); i.removeExtra("tab"); i.removeExtra(Intent.EXTRA_TEXT);      // once is enough, also after a rotation
    }
    static void tell(final String t, final String v) { final Main m = live.get(); if (m != null) m.runOnUiThread(new Runnable() { public void run() { m.event(t, v); } }); }
    private void event(String t, String v) {
        if (!ready) { if (!"resume".equals(t) && !"state".equals(t)) wait.add(new String[] { t, v }); return; }
        web.evaluateJavascript("window.NMXPhoneEvent&&NMXPhoneEvent(" + JSONObject.quote(t) + "," + JSONObject.quote(v) + ")", null);
    }
    private void open(String url) { try { if (url != null && url.startsWith("https://")) startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Exception e) { /* no browser */ } }

    /** What the page may ask the phone to do. */
    private final class Bridge {
        private final Context c = getApplicationContext();
        @JavascriptInterface public String token() { return Store.get(c, "token"); }
        @JavascriptInterface public String cached() { return Store.get(c, "data"); }
        @JavascriptInterface public String prefs() { return Store.get(c, "prefs"); }
        @JavascriptInterface public String info() {
            JSONObject o = new JSONObject();
            try {
                o.put("ver", Net.version(c)).put("os", Build.VERSION.RELEASE).put("model", Build.MANUFACTURER + " " + Build.MODEL).put("notif", Note.allowed(c));
                o.put("battery", c.getSystemService(PowerManager.class).isIgnoringBatteryOptimizations(c.getPackageName()));
                String e = Store.get(c, "endpoint");
                o.put("push", e.length() > 0 ? "ok" : "wait");
                if (e.length() > 0) o.put("endpoint", e).put("p256dh", Store.get(c, "pub")).put("auth", Store.get(c, "auth"));
            } catch (Exception x) { /* what we have is enough */ }
            return o.toString();
        }
        @JavascriptInterface public void setToken(String j) {
            try { JSONObject o = new JSONObject(j); Store.set(c, "vapid", o.optString("vapid")); Store.set(c, "token", o.getString("token")); } catch (Exception e) { return; }
            Store.keys(c); Sync.every(c); Push.register(c);
        }
        @JavascriptInterface public void leave() { Store.forget(c); Sync.every(c); Alarm.next(c); }
        @JavascriptInterface public void setPrefs(String j) { Store.set(c, "prefs", j); Alarm.next(c); }
        @JavascriptInterface public void saved(String j) { try { Sync.keep(c, new JSONObject(j)); } catch (Exception e) { /* the job will */ } }
        @JavascriptInterface public void open(String u) { Main.this.open(u); }
        @JavascriptInterface public void share(final String t) {
            runOnUiThread(new Runnable() { public void run() { try { startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, t), null)); } catch (Exception e) { /* nothing to share with */ } } });
        }
        @JavascriptInterface public void buzz() { try { c.getSystemService(Vibrator.class).vibrate(VibrationEffect.createOneShot(12, 70)); } catch (Exception e) { /* silent phone */ } }
        @JavascriptInterface public boolean canHear() { return SpeechRecognizer.isRecognitionAvailable(c); }
        @JavascriptInterface public void listen(final String lang) { runOnUiThread(new Runnable() { public void run() { hear("hi-IN".equals(lang) ? "hi-IN" : "en-IN"); } }); }
        @JavascriptInterface public void hush(final String how) { runOnUiThread(new Runnable() { public void run() { if (ears == null) return; if ("drop".equals(how)) deaf("aborted"); else ears.stopListening(); } }); }
        @JavascriptInterface public void ready() { runOnUiThread(new Runnable() { public void run() { ready = true; List<String[]> l = new ArrayList<String[]>(wait); wait.clear(); for (String[] w : l) event(w[0], w[1]); } }); }
        @JavascriptInterface public void askNotif() {
            runOnUiThread(new Runnable() { public void run() {
                boolean asked = Store.get(c, "asked").length() > 0;
                if (Build.VERSION.SDK_INT >= 33 && (!asked || shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS))) { Store.set(c, "asked", "1"); requestPermissions(new String[] { Manifest.permission.POST_NOTIFICATIONS }, 1); }
                else startActivity(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName()));
            } });
        }
        @SuppressLint("BatteryLife")
        @JavascriptInterface public void askBattery() { runOnUiThread(new Runnable() { public void run() { try { startActivity(new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:" + getPackageName()))); } catch (Exception e) { startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)); } } }); }
    }
}
