package com.zeki.kalem;

import android.app.Activity;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.provider.MediaStore;
import android.util.Base64;
import android.webkit.*;
import android.widget.Toast;
import java.io.OutputStream;

public class MainActivity extends Activity {
    private ValueCallback<Uri[]> secim;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        WebView w = new WebView(this);
        w.getSettings().setJavaScriptEnabled(true);
        w.addJavascriptInterface(this, "Android");
        w.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (secim != null) secim.onReceiveValue(null);
                secim = cb;
                Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                i.setType("*/*");
                i.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"image/*", "application/pdf"});
                startActivityForResult(i, 1);
                return true;
            }
        });
        setContentView(w);
        w.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == 1 && secim != null) {
            secim.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(res, data));
            secim = null;
        }
    }

    @JavascriptInterface
    public void kaydet(String veri, String ad) {
        String mesaj = "Kaydedildi: Galeri > ZekiKalem";
        try {
            ContentValues v = new ContentValues();
            v.put("_display_name", ad);
            v.put("mime_type", "image/png");
            v.put("relative_path", "Pictures/ZekiKalem");
            Uri u = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
            try (OutputStream o = getContentResolver().openOutputStream(u)) {
                o.write(Base64.decode(veri.substring(veri.indexOf(',') + 1), Base64.DEFAULT));
            }
        } catch (Exception e) {
            mesaj = "Kaydedilemedi: " + e.getMessage();
        }
        final String m = mesaj;
        runOnUiThread(() -> Toast.makeText(this, m, Toast.LENGTH_LONG).show());
    }

    @JavascriptInterface
    public void cikis() {
        runOnUiThread(() -> finishAndRemoveTask());
    }

    @Override
    public void onBackPressed() {
        moveTaskToBack(true);  // çizimler kaybolmasın
    }
}
