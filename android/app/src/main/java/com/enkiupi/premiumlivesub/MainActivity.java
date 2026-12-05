package com.enkiupi.premiumlivesub;
import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.net.Uri;
import android.provider.Settings;
import android.view.*;
import android.widget.*;
public class MainActivity extends Activity {
 WindowManager wm; TextView overlay; int opacity=0;
 @Override public void onCreate(Bundle b){super.onCreate(b); wm=getSystemService(WindowManager.class);
 LinearLayout root=new LinearLayout(this); root.setOrientation(1); root.setPadding(24,48,24,24);
 TextView title=new TextView(this); title.setText("Premium Live Sub — Android overlay test"); root.addView(title);
 Button start=new Button(this); start.setText("Hiện phụ đề thử nghiệm"); root.addView(start);
 start.setOnClickListener(v->{if(!Settings.canDrawOverlays(this)){startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,Uri.parse("package:"+getPackageName())));return;} showOverlay();});
 SeekBar slider=new SeekBar(this); slider.setMax(100); root.addView(slider); slider.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onStartTrackingTouch(SeekBar s){} public void onStopTrackingTouch(SeekBar s){} public void onProgressChanged(SeekBar s,int p,boolean u){opacity=p; if(overlay!=null)overlay.setBackgroundColor(Color.argb(p*255/100,0,0,0));}});
 Button stop=new Button(this);stop.setText("Tắt phụ đề");root.addView(stop);stop.setOnClickListener(v->removeOverlay());setContentView(root);}
 void showOverlay(){if(overlay!=null)return; overlay=new TextView(this);overlay.setText("🇯🇵 JA → 🇻🇳 VI\nĐây là phụ đề mẫu, chưa dịch trực tiếp.");overlay.setTextColor(Color.WHITE);overlay.setTextSize(18);overlay.setShadowLayer(3,0,1,Color.BLACK);overlay.setPadding(16,8,16,8);overlay.setBackgroundColor(Color.argb(opacity*255/100,0,0,0));
 WindowManager.LayoutParams p=new WindowManager.LayoutParams(-2,-2,WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,PixelFormat.TRANSLUCENT);p.gravity=Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL;p.y=100;wm.addView(overlay,p);}
 void removeOverlay(){if(overlay!=null){wm.removeView(overlay);overlay=null;}}
 @Override protected void onDestroy(){removeOverlay();super.onDestroy();}
}