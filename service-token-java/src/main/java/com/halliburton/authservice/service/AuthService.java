package com.halliburton.authservice.service;

import com.halliburton.authservice.dto.TokenResponse;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.Resource;
import org.springframework.core.io.ResourceLoader;
import org.springframework.stereotype.Service;

import javax.crypto.SecretKey;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Date;
import java.util.List;

@Service
public class AuthService {
    private final SecretKey secretKey;
    private final long expirationMs;
    private final Resource usersFile;

    public AuthService(
            @Value("${jwt.secret}") String secret,
            @Value("${jwt.expiration-ms}") long expirationMs,
            @Value("${users-file}") String usersFilePath,
            ResourceLoader resourceLoader) throws IOException {
        this.secretKey = Keys.hmacShaKeyFor(secret.getBytes(StandardCharsets.UTF_8));
        this.expirationMs = expirationMs;
        this.usersFile = resourceLoader.getResource(usersFilePath);
    }

    public TokenResponse login(String username, String password) {
        try {
            List<String> lines = Files.readAllLines(Path.of(usersFile.getURI()));
            for (String line : lines) {
                String trimmed = line.trim();
                if (trimmed.isEmpty() || trimmed.startsWith("#")) {
                    continue;
                }
                String[] parts = trimmed.split("=");
                if (parts.length != 3) {
                    continue;
                }
                if (parts[0].equals(username) && parts[1].equals(password)) {
                    String role = parts[2];
                    String token = Jwts.builder()
                            .subject(username)
                            .claim("role", role)
                            .issuedAt(new Date())
                            .expiration(new Date(System.currentTimeMillis() + expirationMs))
                            .signWith(secretKey, SignatureAlgorithm.HS512)
                            .compact();
                    return new TokenResponse(token, role);
                }
            }
        } catch (IOException e) {
            throw new IllegalStateException("Unable to load user credentials", e);
        }

        throw new IllegalArgumentException("Invalid username or password");
    }
}
