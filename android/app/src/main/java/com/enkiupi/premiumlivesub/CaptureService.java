package com.enkiupi.premiumlivesub;
import android.app.*;
import android.content.*;
import android.media.projection.*;
import android.os.*;
public class CaptureService extends Service {
 private MediaProjection projection;
 private PlaybackCapture capture;
 private long samples;
 public IBinder onBind(Intent i){return null;}
 public int onStartCommand(Intent i,int flags,int id){
 if(i==null){stopSelf();return START_NOT_STICKY;}
 if("stop".equals(i.getAction())){stopSelf();return START_NOT_STICKY;}
 if(projection!=null)return START_NOT_STICKY;
 NotificationManager nm=getSystemService(NotificationManager.class);
 nm.createNotificationChannel(new NotificationChannel("capture","Live Sub capture",NotificationManager.IMPORTANCE_LOW));
 PendingIntent stop=PendingIntent.getService(this,1,new Intent(this,CaptureService.class).setAction("stop"),PendingIntent.FLAG_IMMUTABLE);
 if("stop".equals(i.getAction())){stopSelf();return START_NOT_STICKY;}
 startForeground(7,new Notification.Builder(this,"capture").setSmallIcon(android.R.drawable.ic_btn_speak_now).setContentTitle("Premium Live Sub").setContentText("Đang kiểm tra thu âm").addAction(new Notification.Action.Builder(null,"Dừng",stop).build()).build(),android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
 try{
 projection=getSystemService(MediaProjectionManager.class).getMediaProjection(i.getIntExtra("code",0),i.getParcelableExtra("data"));
 projection.registerCallback(new MediaProjection.Callback(){public void onStop(){stopSelf();}},new Handler(Looper.getMainLooper()));
 capture=new PlaybackCapture(projection);
 capture.start((pcm,n)->{samples+=n;if(samples%16000<n)android.util.Log.i("PremiumCapture","PCM samples: "+samples);});
 }catch(RuntimeException e){android.util.Log.e("PremiumCapture","Capture failed",e);stopSelf();}
 return START_NOT_STICKY;
 }
 public void onDestroy(){if(capture!=null)capture.close();if(projection!=null)projection.stop();stopForeground(true);super.onDestroy();}
}
