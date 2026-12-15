package com.jack.sunrise;
import android.content.Context;
import android.media.MediaPlayer;
import android.util.AtomicFile;
import java.io.*;
import java.net.*;
import java.security.MessageDigest;
import org.json.JSONObject;
final class SunriseAssets {
 private final Context c;
 private final File audio, stamp;
 private static final String MANIFEST="https://raw.githubusercontent.com/jackboothlander-creator/Sunrise-Fire-TV/sunrise-live/manifest.json";
 SunriseAssets(Context c){this.c=c;audio=new File(c.getFilesDir(),"dawn.ogg");stamp=new File(c.getFilesDir(),"dawn.version");}
 private byte[] fetch(String address,int max)throws Exception{
  URL url=new URL(address);String host=url.getHost();
  if(!"https".equals(url.getProtocol())||(!host.equals("raw.githubusercontent.com")&&!host.equals("upload.wikimedia.org"))||url.getUserInfo()!=null||url.getPort()!=-1)throw new IOException("Invalid source");
  javax.net.ssl.HttpsURLConnection con=(javax.net.ssl.HttpsURLConnection)url.openConnection();con.setInstanceFollowRedirects(false);con.setConnectTimeout(8000);con.setReadTimeout(12000);con.setRequestProperty("User-Agent","Sunrise-Fire-TV/4.0 (household dawn chorus)");
  try{if(con.getResponseCode()!=200)throw new IOException("HTTP "+con.getResponseCode());try(InputStream in=con.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] buf=new byte[16384];int n;while((n=in.read(buf))!=-1){if(out.size()+n>max)throw new IOException("Too large");out.write(buf,0,n);}return out.toByteArray();}}finally{con.disconnect();}
 }
 private String hash(byte[] data,String algorithm)throws Exception{StringBuilder s=new StringBuilder();for(byte b:MessageDigest.getInstance(algorithm).digest(data))s.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return s.toString();}
 private void write(File f,byte[] data)throws IOException{AtomicFile atomic=new AtomicFile(f);FileOutputStream out=atomic.startWrite();try{out.write(data);atomic.finishWrite(out);}catch(IOException e){atomic.failWrite(out);throw e;}}
 synchronized void check(){
  try{JSONObject manifest=new JSONObject(new String(fetch(MANIFEST,8192),"UTF-8"));if(manifest.optInt("schema")!=1||!manifest.optBoolean("approved"))return;JSONObject entry=manifest.getJSONObject("audio");String strong=entry.optString("sha256"),legacy=entry.optString("sha1");boolean useStrong=strong.matches("[a-f0-9]{64}");String expected=useStrong?strong:legacy;if(!useStrong&&!legacy.matches("[a-f0-9]{40}"))return;
   if(audio.isFile()&&stamp.isFile()){try(FileInputStream in=new FileInputStream(stamp)){byte[] b=new byte[128];int n=in.read(b);if(n>0&&expected.equals(new String(b,0,n,"UTF-8")))return;}}
   int size=entry.getInt("bytes");if(size<1024||size>24000000)return;byte[] bytes=fetch(entry.getString("url"),size);if(bytes.length!=size||!hash(bytes,useStrong?"SHA-256":"SHA-1").equals(expected)||bytes[0]!='O'||bytes[1]!='g'||bytes[2]!='g'||bytes[3]!='S')return;
   File tmp=new File(c.getFilesDir(),"dawn.validate.ogg");try{try(FileOutputStream out=new FileOutputStream(tmp)){out.write(bytes);}MediaPlayer p=new MediaPlayer();try{p.setDataSource(tmp.getAbsolutePath());p.prepare();if(p.getDuration()<60000)return;}finally{p.release();}write(audio,bytes);write(stamp,expected.getBytes("UTF-8"));}finally{tmp.delete();}
  }catch(Exception ignored){}
 }
 MediaPlayer player(){if(audio.isFile()){MediaPlayer p=new MediaPlayer();try{p.setDataSource(audio.getAbsolutePath());p.prepare();return p;}catch(Exception ex){p.release();}}return MediaPlayer.create(c,R.raw.birds);}
 boolean downloaded(){return audio.isFile();}
}
