package town.kazemi.explore;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.DisplayCutout;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.util.Locale;
import org.json.JSONException;
import org.json.JSONObject;

public final class GameActivity extends Activity {
    private FrameLayout root;
    private WebView browser;
    private RoomLink roomLink;
    private boolean loaded;
    private long lastBack;
    private Toast exitHint;
    private int left, top, right, bottom;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams params = getWindow().getAttributes();
            params.layoutInDisplayCutoutMode = Build.VERSION.SDK_INT >= 30
                    ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
                    : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            getWindow().setAttributes(params);
        }
        if (Build.VERSION.SDK_INT >= 29) {
            getWindow().setNavigationBarContrastEnforced(false);
            getWindow().setStatusBarContrastEnforced(false);
        }
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.rgb(16, 27, 46));
        setContentView(root);
        immersive();
        if (Build.VERSION.SDK_INT >= 28) {
            root.setOnApplyWindowInsetsListener((v, insets) -> {
                DisplayCutout cut = insets.getDisplayCutout();
                left = cut == null ? 0 : cut.getSafeInsetLeft();
                top = cut == null ? 0 : cut.getSafeInsetTop();
                right = cut == null ? 0 : cut.getSafeInsetRight();
                bottom = cut == null ? 0 : cut.getSafeInsetBottom();
                updateInsets();
                return insets;
            });
            root.requestApplyInsets();
        }
        if (Build.VERSION.SDK_INT >= 33)
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::dispatchBack);
        openGame();
    }

    private void immersive() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController controller = getWindow().getInsetsController();
            if (controller != null) {
                controller.setSystemBarsBehavior(
                    WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                controller.hide(WindowInsets.Type.systemBars());
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
                    View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                    View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }
    }

    private void updateInsets() {
        if (!loaded || browser == null) return;
        browser.evaluateJavascript(String.format(Locale.ROOT,
            "(function(){var a={left:%d,top:%d,right:%d,bottom:%d},r=window.devicePixelRatio||1;"
            + "for(var k in a){a[k]=Math.ceil(a[k]/r);"
            + "document.documentElement.style.setProperty('--safe-'+k,a[k]+'px')}"
            + "window.dispatchEvent(new CustomEvent('kaze:insets',{detail:a}));})();",
            left, top, right, bottom), null);
    }

    // The offline WebView only loads packaged assets. Expose one fixed preference
    // value, never arbitrary file paths, keys or JavaScript evaluation.
    public static final class GamePrefs {
        private final SharedPreferences prefs;

        GamePrefs(SharedPreferences prefs) { this.prefs = prefs; }

        @JavascriptInterface public String read() {
            return prefs.getString("controls", "");
        }

        @JavascriptInterface public boolean write(String json) {
            if (json == null || json.length() > 16384) return false;
            try {
                new JSONObject(json);
            } catch (JSONException invalid) {
                return false;
            }
            // Called on WebView's bridge thread only on a user change. Persist
            // before acknowledging so a cold restart immediately after save works.
            return prefs.edit().putString("controls", json).commit();
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void openGame() {
        loaded = false;
        final AssetOrigin origin = new AssetOrigin(getAssets());
        try {
            browser = new WebView(this);
        } catch (RuntimeException noWebView) {
            showError("请先启用或更新 Android System WebView，再打开风见町。");
            return;
        }
        WebSettings settings = browser.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        roomLink = new RoomLink(browser);
        browser.addJavascriptInterface(roomLink, "KazeLAN");
        browser.addJavascriptInterface(
            new GamePrefs(getSharedPreferences("kazemachi", MODE_PRIVATE)), "KazePreferences");
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setBlockNetworkLoads(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setUseWideViewPort(true);
        settings.setTextZoom(100);
        if (Build.VERSION.SDK_INT >= 33) settings.setAlgorithmicDarkeningAllowed(false);
        browser.setBackgroundColor(Color.rgb(16, 27, 46));
        browser.setOverScrollMode(View.OVER_SCROLL_NEVER);
        browser.setVerticalScrollBarEnabled(false);
        browser.setHorizontalScrollBarEnabled(false);
        browser.setHapticFeedbackEnabled(false);
        browser.setOnLongClickListener(v -> true);
        browser.setWebChromeClient(new WebChromeClient());
        browser.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
                return origin.serve(req);
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                return !req.isForMainFrame() || !AssetOrigin.local(req.getUrl())
                    || !"index.html".equals(AssetOrigin.file(req.getUrl()));
            }
            @Override public void onPageFinished(WebView view, String url) {
                if (view != browser) return;
                loaded = true;
                updateInsets();
                immersive();
            }
            @Override public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                if (view == browser) {
                    releaseRoom();
                    loaded = false;
                    root.removeView(view);
                    browser = null;
                    view.destroy();
                    showError("图形进程已停止。请关闭其他大型应用，再重新进入。");
                }
                return true;
            }
        });
        root.addView(browser, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        browser.requestFocus();
        browser.loadUrl(AssetOrigin.START);
    }

    private void showError(String message) {
        if (isFinishing() || isDestroyed()) return;
        new AlertDialog.Builder(this).setTitle("风见町").setMessage(message)
            .setPositiveButton("重试", (d,i) -> openGame())
            .setNegativeButton("退出", (d,i) -> finish())
            .setCancelable(false).show();
    }

    private void sendEvent(String name) {
        if (browser != null && loaded)
            browser.evaluateJavascript("window.dispatchEvent(new Event('kaze:" + name + "'))", null);
    }

    private void dispatchBack() {
        if (browser == null || !loaded) {
            exitOrHint();
            return;
        }
        browser.evaluateJavascript(
            "window.dispatchEvent(new Event('kaze:back',{cancelable:true}))",
            result -> {
                if ("false".equals(result)) lastBack = 0;
                else exitOrHint();
            });
    }

    @Override public void onBackPressed() { dispatchBack(); }

    private void exitOrHint() {
        if (isFinishing() || isDestroyed()) return;
        long now = SystemClock.elapsedRealtime();
        if (lastBack != 0 && now - lastBack < 2000) {
            if (exitHint != null) exitHint.cancel();
            finish();
        } else {
            lastBack = now;
            exitHint = Toast.makeText(this, "再按一次返回键退出风见町", Toast.LENGTH_SHORT);
            exitHint.show();
        }
    }

    @Override public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) immersive();
    }

    @Override protected void onResume() {
        super.onResume();
        immersive();
        if (browser != null) {
            browser.onResume();
            sendEvent("resume");
        }
    }

    @Override protected void onPause() {
        lastBack = 0;
        if (browser != null) {
            sendEvent("pause");
            browser.onPause();
        }
        super.onPause();
    }

    private void releaseRoom() {
        if (roomLink != null) {
            roomLink.destroy();
            roomLink = null;
        }
    }

    @Override protected void onDestroy() {
        releaseRoom();
        if (exitHint != null) exitHint.cancel();
        if (browser != null) {
            loaded = false;
            root.removeView(browser);
            browser.destroy();
            browser = null;
        }
        super.onDestroy();
    }
}
