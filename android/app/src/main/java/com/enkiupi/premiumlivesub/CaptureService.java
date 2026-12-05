package com.enkiupi.premiumlivesub;
import android.app.*;
import android.content.*;
import android.media.projection.*;
import android.os.*;
public class CaptureService extends Service {
 private MediaProjection projection;
 private PlaybackCapture capture;
 private StreamingRecognizer recognizer;
 private com.google.mlkit.nl.translate.Translator translator;
 private final Handler main=new Handler(Looper.getMainLooper());
 private android.view.WindowManager wm;
 private android.widget.TextView caption;
 private int generation;
 private boolean active;
 private void showCaption(String value){
 if(!android.provider.Settings.canDrawOverlays(this))return;
 if(caption==null){
 wm=getSystemService(android.view.WindowManager.class);caption=new android.widget.TextView(this);caption.setTextColor(-1);caption.setTextSize(20);caption.setShadowLayer(3,0,1,0xff000000);caption.setPadding(16,8,16,8);
 android.view.WindowManager.LayoutParams p=new android.view.WindowManager.LayoutParams(-2,-2,android.view.WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,android.view.WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,android.graphics.PixelFormat.TRANSLUCENT);p.gravity=android.view.Gravity.BOTTOM|android.view.Gravity.CENTER_HORIZONTAL;p.y=120;wm.addView(caption,p);}
 caption.setText(value);
 }
 private void translate(String text){
 if(!active)return;
 int id=++generation;
 showCaption("ZH → VI");
 translator.translate(text).addOnSuccessListener(t->{if(active&&id==generation)showCaption("ZH → VI\n"+t);}).addOnFailureListener(e->{if(active&&id==generation)showCaption("Không dịch được");});
 }
 public IBinder onBind(Intent i){return null;}
 public int onStartCommand(Intent i,int flags,int id){
 if(i==null){stopSelf();return START_NOT_STICKY;}
 if("stop".equals(i.getAction())){stopSelf();return START_NOT_STICKY;}
 if(projection!=null)return START_NOT_STICKY;
 NotificationManager nm=getSystemService(NotificationManager.class);
 nm.createNotificationChannel(new NotificationChannel("capture","Live Sub capture",NotificationManager.IMPORTANCE_LOW));
 PendingIntent stop=PendingIntent.getService(this,1,new Intent(this,CaptureService.class).setAction("stop"),PendingIntent.FLAG_IMMUTABLE);
 startForeground(7,new Notification.Builder(this,"capture").setSmallIcon(android.R.drawable.ic_btn_speak_now).setContentTitle("Premium Live Sub").setContentText("Đang kiểm tra thu âm").addAction(new Notification.Action.Builder(null,"Dừng",stop).build()).build(),android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
 try{
 projection=getSystemService(MediaProjectionManager.class).getMediaProjection(i.getIntExtra("code",0),i.getParcelableExtra("data"));
 projection.registerCallback(new MediaProjection.Callback(){public void onStop(){stopSelf();}},new Handler(Looper.getMainLooper()));
 active=true;
 translator=com.google.mlkit.nl.translate.Translation.getClient(new com.google.mlkit.nl.translate.TranslatorOptions.Builder().setSourceLanguage("zh").setTargetLanguage("vi").build());
 translator.downloadModelIfNeeded().addOnSuccessListener(v->{if(!active)return;try{
 capture=new PlaybackCapture(projection);
 capture.start((pcm,n)->{try{if(recognizer==null)recognizer=new StreamingRecognizer(getAssets());String text=recognizer.accept(pcm,n);if(!text.isEmpty())main.post(()->translate(text));}catch(RuntimeException | LinkageError e){android.util.Log.e("PremiumCapture","Recognition failed",e);main.post(()->stopSelf());throw new IllegalStateException("Recognition failed",e);}});
 }catch(RuntimeException e){android.util.Log.e("PremiumCapture","Start failed",e);stopSelf();}}).addOnFailureListener(e->{if(active)stopSelf();});
 }catch(RuntimeException e){android.util.Log.e("PremiumCapture","Capture failed",e);stopSelf();}
 return START_NOT_STICKY;
 }
 public void onDestroy(){active=false;generation++;if(capture!=null)capture.close();if(recognizer!=null)recognizer.close();if(translator!=null)translator.close();if(caption!=null)wm.removeView(caption);if(projection!=null)projection.stop();stopForeground(true);super.onDestroy();}
}
