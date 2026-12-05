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
 android.os.Handler handler=new android.os.Handler(android.os.Looper.getMainLooper());
 com.google.mlkit.nl.translate.Translator translator;
 int generation=0;
 String latestCaption="Chưa có bản dịch";
 WindowManager wm; TextView overlay; int opacity=0;
 @Override public void onCreate(Bundle b){super.onCreate(b); wm=getSystemService(WindowManager.class);
 LinearLayout root=new LinearLayout(this); root.setOrientation(1); root.setPadding(24,48,24,24);
 TextView title=new TextView(this); title.setText("Premium Live Sub — Android overlay test"); root.addView(title);
 Button start=new Button(this); start.setText("Hiện phụ đề thử nghiệm"); root.addView(start);
 start.setOnClickListener(v->{if(!Settings.canDrawOverlays(this)){startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,Uri.parse("package:"+getPackageName())));return;} showOverlay();});
 SeekBar slider=new SeekBar(this); slider.setMax(100); root.addView(slider); slider.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onStartTrackingTouch(SeekBar s){} public void onStopTrackingTouch(SeekBar s){} public void onProgressChanged(SeekBar s,int p,boolean u){opacity=p; if(overlay!=null)overlay.setBackgroundColor(Color.argb(p*255/100,0,0,0));}});
 Button stop=new Button(this);stop.setText("Tắt phụ đề");root.addView(stop);stop.setOnClickListener(v->removeOverlay());EditText input=new EditText(this);input.setHint("Nhập văn bản");root.addView(input);
 TextView result=new TextView(this);root.addView(result);
 java.util.List<String> codes=new java.util.ArrayList<>(com.google.mlkit.nl.translate.TranslateLanguage.getAllLanguages());
 codes.sort(java.util.Comparator.comparing(c->java.util.Locale.forLanguageTag(c).getDisplayLanguage()));
 java.util.List<String> names=new java.util.ArrayList<>();for(String c:codes)names.add(java.util.Locale.forLanguageTag(c).getDisplayLanguage()+" ("+c+")");
 Spinner source=new Spinner(this),target=new Spinner(this);
 ArrayAdapter<String> adapter=new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,names);
 source.setAdapter(adapter);target.setAdapter(adapter);source.setSelection(codes.indexOf("zh"));target.setSelection(codes.indexOf("vi"));root.addView(source,root.indexOfChild(input));root.addView(target,root.indexOfChild(input));
 Runnable schedule=()->{
 final int id=++generation; final String value=input.getText().toString();result.setText("");latestCaption="";if(overlay!=null)overlay.setText("");handler.removeCallbacksAndMessages(null);
 if(value.trim().isEmpty())return;
 String from=codes.get(source.getSelectedItemPosition()),to=codes.get(target.getSelectedItemPosition());
 if(from.equals(to)){result.setText(value);return;}
 handler.postDelayed(()->{
 if(translator!=null)translator.close();
 final com.google.mlkit.nl.translate.Translator client=com.google.mlkit.nl.translate.Translation.getClient(new com.google.mlkit.nl.translate.TranslatorOptions.Builder().setSourceLanguage(from).setTargetLanguage(to).build());translator=client;
 result.setText("Đang chuẩn bị dịch…");client.downloadModelIfNeeded().addOnSuccessListener(v->{if(id!=generation)return;client.translate(value).addOnSuccessListener(t->{if(id==generation){result.setText(t);latestCaption=from.toUpperCase(java.util.Locale.ROOT)+" → "+to.toUpperCase(java.util.Locale.ROOT)+"\n"+t;if(overlay!=null)overlay.setText(latestCaption);}}).addOnFailureListener(e->{if(id==generation)result.setText("Không dịch được");});}).addOnFailureListener(e->{if(id==generation)result.setText("Không tải được mô hình dịch");});},500);
 };
 AdapterView.OnItemSelectedListener listener=new AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int pos,long id){schedule.run();}public void onNothingSelected(AdapterView<?> p){}};
 source.setOnItemSelectedListener(listener);target.setOnItemSelectedListener(listener);
 input.addTextChangedListener(new android.text.TextWatcher(){
 public void beforeTextChanged(CharSequence s,int st,int c,int a){}
 public void onTextChanged(CharSequence s,int st,int before,int count){schedule.run();}
 public void afterTextChanged(android.text.Editable e){}
 });Button captureButton=new Button(this);captureButton.setText("Kiểm tra thu âm nội bộ");root.addView(captureButton);captureButton.setOnClickListener(v->{if(checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=android.content.pm.PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},42);return;}startActivityForResult(getSystemService(android.media.projection.MediaProjectionManager.class).createScreenCaptureIntent(),43);});setContentView(root);}
 @Override protected void onActivityResult(int request,int result,Intent data){super.onActivityResult(request,result,data);if(request==43&&result==RESULT_OK&&data!=null)startForegroundService(new Intent(this,CaptureService.class).putExtra("code",result).putExtra("data",data));}
 void showOverlay(){if(overlay!=null)return; overlay=new TextView(this);overlay.setText(latestCaption);overlay.setTextColor(Color.WHITE);overlay.setTextSize(18);overlay.setShadowLayer(3,0,1,Color.BLACK);overlay.setPadding(16,8,16,8);overlay.setBackgroundColor(Color.argb(opacity*255/100,0,0,0));
 WindowManager.LayoutParams p=new WindowManager.LayoutParams(-2,-2,WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,PixelFormat.TRANSLUCENT);p.gravity=Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL;p.y=100;wm.addView(overlay,p);}
 void removeOverlay(){if(overlay!=null){wm.removeView(overlay);overlay=null;}}
 @Override protected void onDestroy(){generation++;handler.removeCallbacksAndMessages(null);if(translator!=null)translator.close();removeOverlay();super.onDestroy();}
}