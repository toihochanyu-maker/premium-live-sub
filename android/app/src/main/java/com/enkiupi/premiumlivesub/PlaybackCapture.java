package com.enkiupi.premiumlivesub;
import android.media.*;
import android.media.projection.MediaProjection;
public final class PlaybackCapture implements AutoCloseable {
 public interface Sink { void onSamples(short[] pcm,int count); }
 private final AudioRecord record;
 private volatile boolean running;
 private Thread worker;
 public PlaybackCapture(MediaProjection projection){
 AudioFormat format=new AudioFormat.Builder().setSampleRate(16000).setChannelMask(AudioFormat.CHANNEL_IN_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build();
 int min=AudioRecord.getMinBufferSize(16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);
 if(min<=0)throw new IllegalStateException("Unsupported audio format");
 AudioPlaybackCaptureConfiguration config=new AudioPlaybackCaptureConfiguration.Builder(projection).addMatchingUsage(AudioAttributes.USAGE_MEDIA).addMatchingUsage(AudioAttributes.USAGE_GAME).addMatchingUsage(AudioAttributes.USAGE_UNKNOWN).build();
 record=new AudioRecord.Builder().setAudioFormat(format).setBufferSizeInBytes(Math.max(min,6400)).setAudioPlaybackCaptureConfig(config).build();
 if(record.getState()!=AudioRecord.STATE_INITIALIZED){record.release();throw new IllegalStateException("Audio initialization failed");}
 }
 public synchronized void start(Sink sink){
 if(worker!=null)throw new IllegalStateException("Already started");
 record.startRecording();running=true;
 worker=new Thread(()->{short[] pcm=new short[1600];try{while(running){int n=record.read(pcm,0,pcm.length);if(n<0)break;if(n>0&&running)sink.onSamples(java.util.Arrays.copyOf(pcm,n),n);}}catch(RuntimeException | LinkageError e){android.util.Log.e("PremiumCapture","Worker stopped",e);}finally{running=false;}},"premium-playback");worker.start();
 }
 @Override public synchronized void close(){running=false;try{record.stop();}catch(IllegalStateException ignored){}if(worker!=null){try{worker.join(1000);}catch(InterruptedException e){Thread.currentThread().interrupt();}}record.release();}
}
