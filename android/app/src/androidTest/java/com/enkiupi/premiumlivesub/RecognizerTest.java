package com.enkiupi.premiumlivesub;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;
@RunWith(AndroidJUnit4.class)
public class RecognizerTest {
 @Test public void nativeModelLoadsAndProcessesSilence(){
 long start=android.os.SystemClock.elapsedRealtime();
 try(StreamingRecognizer recognizer=new StreamingRecognizer(InstrumentationRegistry.getInstrumentation().getTargetContext().getAssets())){
 short[] pcm=new short[1600];
 for(int i=0;i<100;i++)assertEquals("",recognizer.accept(pcm,pcm.length));
 }
 android.util.Log.i("PremiumBenchmark","10 seconds PCM processed in "+(android.os.SystemClock.elapsedRealtime()-start)+" ms");
 }
}
