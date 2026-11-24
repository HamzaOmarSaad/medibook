package medibook;
import java.io.*; import java.util.*;
public final class ConfigLoader { private static final Properties P=new Properties(); static { try(InputStream in=ConfigLoader.class.getClassLoader().getResourceAsStream("config.properties")){ if(in==null) throw new IllegalStateException("config.properties missing"); P.load(in); } catch(IOException e){throw new ExceptionInInitializerError(e);} } public static String get(String key){return P.getProperty(key);} public static int teamNumber(){return Integer.parseInt(get("TEAM_NUMBER"));} private ConfigLoader(){} }
