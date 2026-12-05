package com.enkiupi.premiumlivesub;
import android.content.res.AssetManager;
import com.k2fsa.sherpa.onnx.*;
public final class StreamingRecognizer implements AutoCloseable {
 private final OnlineRecognizer recognizer;
 private final OnlineStream stream;
 public StreamingRecognizer(AssetManager assets){
 String dir="sherpa-onnx-streaming-zipformer-bilingual-zh-en-2023-02-20/";
 OnlineTransducerModelConfig transducer=new OnlineTransducerModelConfig();
 transducer.setEncoder(dir+"encoder-epoch-99-avg-1.int8.onnx");
 transducer.setDecoder(dir+"decoder-epoch-99-avg-1.onnx");
 transducer.setJoiner(dir+"joiner-epoch-99-avg-1.int8.onnx");
 OnlineModelConfig model=new OnlineModelConfig();model.setTransducer(transducer);model.setTokens(dir+"tokens.txt");model.setModelType("zipformer");
 OnlineRecognizerConfig config=new OnlineRecognizerConfig();config.setModelConfig(model);
 recognizer=new OnlineRecognizer(assets,config);stream=recognizer.createStream("");
 }
 public String accept(short[] pcm,int count){
 float[] samples=new float[count];for(int i=0;i<count;i++)samples[i]=pcm[i]/32768f;
 stream.acceptWaveform(samples,16000);
 while(recognizer.isReady(stream))recognizer.decode(stream);
 if(!recognizer.isEndpoint(stream))return "";
 String text=recognizer.getResult(stream).getText();recognizer.reset(stream);return text==null?"":text.trim();
 }
 public void close(){stream.release();recognizer.release();}
}
