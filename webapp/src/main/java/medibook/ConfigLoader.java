package medibook;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

public final class ConfigLoader {
    private static final Properties P = new Properties();

    static {
        load("team.properties");
        load("config.properties");
    }

    private static void load(String resource) {
        try (InputStream in = ConfigLoader.class.getClassLoader().getResourceAsStream(resource)) {
            if (in == null) {
                throw new IllegalStateException(resource + " missing from application resources");
            }
            P.load(in);
        } catch (IOException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    public static String get(String key) {
        return P.getProperty(key);
    }

    public static int teamNumber() {
        return Integer.parseInt(get("TEAM_NUMBER").trim());
    }

    public static String clinicName() {
        return "MediBook-" + teamNumber();
    }

    private ConfigLoader() {}
}
