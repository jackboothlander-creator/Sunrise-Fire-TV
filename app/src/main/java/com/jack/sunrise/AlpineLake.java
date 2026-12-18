package com.jack.sunrise;

import android.content.res.AssetManager;
import android.graphics.*;
import java.io.InputStream;
import java.util.Locale;
import java.util.concurrent.Executors;
import java.util.concurrent.ExecutorService;

// Decode only adjacent frames, including one ahead of the current blend.
final class AlpineLake {
 private final AssetManager assets;
 private final Paint brush = new Paint(Paint.FILTER_BITMAP_FLAG);
 private final ExecutorService worker = Executors.newSingleThreadExecutor();
 private final Bitmap[] cache = new Bitmap[3];
 private final int[] keys = {-1,-1,-1};
 private volatile boolean busy, failed;
 private volatile int wanted;
 private Bitmap previous;

 AlpineLake(AssetManager assets) { this.assets=assets; }
 void close() { worker.shutdownNow(); }
 private synchronized Bitmap at(int i) {
  return keys[i%3]==i ? cache[i%3] : null;
 }
 private void load(int start) {
  try {
   for(int i=start;i<=Math.min(90,start+2);i++) {
    if(Thread.currentThread().isInterrupted() || Math.abs(start-wanted)>1) return;
    if(at(i)!=null) continue;
    try(InputStream in=assets.open(String.format(Locale.ROOT,"alpine/%03d.jpg",i))) {
     Bitmap b=BitmapFactory.decodeStream(in);
     if(b==null) { failed=true; return; }
     synchronized(this) { cache[i%3]=b; keys[i%3]=i; }
    }
   }
  } catch(java.io.IOException e) { failed=true; }
  finally { busy=false; }
 }
 boolean draw(Canvas canvas,float w,float h,double progress) {
  if(failed) return false;
  double position=Math.min(1,Math.max(0,progress))*90;
  int i=Math.min(89,(int)position);
  wanted=i;
  Bitmap first=at(i), second=at(i+1);
  if(!busy && (first==null || second==null || (i<89 && at(i+2)==null))) {
   busy=true;
   worker.execute(()->load(i));
  }
  if(first!=null) previous=first;
  if(previous==null) { canvas.drawColor(Color.BLACK); return true; }
  float scale=Math.max(w/1280f,h/720f);
  RectF dst=new RectF(w/2-640*scale,h/2-360*scale,w/2+640*scale,h/2+360*scale);
  brush.setAlpha(255);
  canvas.drawBitmap(previous,null,dst,brush);
  if(first!=null && second!=null) {
   brush.setAlpha((int)Math.round(255*(position-i)));
   canvas.drawBitmap(second,null,dst,brush);
  }
  return true;
 }
}
