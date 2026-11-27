import java.io.BufferedReader;
import java.io.InputStreamReader;
import org.springframework.security.crypto.bcrypt.BCrypt;
class PasswordHash {
    public static void main(String[] args) throws Exception {
        String password = new BufferedReader(new InputStreamReader(System.in)).readLine();
        if (password == null || password.length() < 8 || password.length() > 20) throw new IllegalArgumentException("Expected 8-20 character password on stdin");
        System.out.print(BCrypt.hashpw(password, BCrypt.gensalt(12)));
    }
}
