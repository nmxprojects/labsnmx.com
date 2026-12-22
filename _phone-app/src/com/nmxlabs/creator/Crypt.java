package com.nmxlabs.creator;

import java.io.ByteArrayOutputStream;
import java.math.BigInteger;
import java.security.AlgorithmParameters;
import java.security.KeyFactory;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.PrivateKey;
import java.security.PublicKey;
import java.security.SecureRandom;
import java.security.interfaces.ECPublicKey;
import java.security.spec.ECGenParameterSpec;
import java.security.spec.ECParameterSpec;
import java.security.spec.ECPoint;
import java.security.spec.ECPublicKeySpec;
import java.security.spec.PKCS8EncodedKeySpec;
import java.util.Arrays;
import java.util.Base64;
import javax.crypto.Cipher;
import javax.crypto.KeyAgreement;
import javax.crypto.Mac;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/** Web Push message encryption, the receiving side (RFC 8291, aes128gcm). Only this phone can read its alerts. */
final class Crypt {
    private Crypt() {}

    /** { private key (PKCS8), public point (65 bytes), auth secret (16 bytes) }, each base64url without padding. */
    static String[] newKeys() throws Exception {
        KeyPairGenerator g = KeyPairGenerator.getInstance("EC");
        g.initialize(new ECGenParameterSpec("secp256r1"));
        KeyPair k = g.generateKeyPair();
        byte[] auth = new byte[16];
        new SecureRandom().nextBytes(auth);
        return new String[] { b64(k.getPrivate().getEncoded()), b64(point((ECPublicKey) k.getPublic())), b64(auth) };
    }

    static byte[] open(byte[] body, String priv64, String pub64, String auth64) throws Exception {
        if (body == null || body.length < 16 + 4 + 1 + 65 + 17) throw new IllegalArgumentException("short");
        byte[] salt = Arrays.copyOfRange(body, 0, 16);
        int idLen = body[20] & 0xff;
        byte[] from = Arrays.copyOfRange(body, 21, 21 + idLen);
        byte[] sealed = Arrays.copyOfRange(body, 21 + idLen, body.length);
        byte[] pub = un64(pub64), auth = un64(auth64);
        PrivateKey priv = KeyFactory.getInstance("EC").generatePrivate(new PKCS8EncodedKeySpec(un64(priv64)));
        KeyAgreement ka = KeyAgreement.getInstance("ECDH");
        ka.init(priv);
        ka.doPhase(toPublic(from), true);
        byte[] shared = ka.generateSecret();
        byte[] ikm = hmac(hmac(auth, shared), cat("WebPush: info\0".getBytes("UTF-8"), pub, from, new byte[] { 1 }));
        byte[] prk = hmac(salt, ikm);
        byte[] key = Arrays.copyOf(hmac(prk, cat("Content-Encoding: aes128gcm\0".getBytes("UTF-8"), new byte[] { 1 })), 16);
        byte[] nonce = Arrays.copyOf(hmac(prk, cat("Content-Encoding: nonce\0".getBytes("UTF-8"), new byte[] { 1 })), 12);
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
        c.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"), new GCMParameterSpec(128, nonce));
        byte[] plain = c.doFinal(sealed);
        int end = plain.length - 1;
        while (end >= 0 && plain[end] == 0) end--;              // padding: zeros after a 0x02 marker
        if (end < 0 || plain[end] != 2) throw new IllegalArgumentException("padding");
        return Arrays.copyOf(plain, end);
    }

    static String b64(byte[] b) { return Base64.getUrlEncoder().withoutPadding().encodeToString(b); }
    static byte[] un64(String s) { return Base64.getUrlDecoder().decode(s); }

    private static byte[] hmac(byte[] key, byte[] data) throws Exception {
        Mac m = Mac.getInstance("HmacSHA256");
        m.init(new SecretKeySpec(key, "HmacSHA256"));
        return m.doFinal(data);
    }
    private static byte[] cat(byte[]... parts) {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        for (byte[] p : parts) o.write(p, 0, p.length);
        return o.toByteArray();
    }
    private static byte[] point(ECPublicKey k) {
        byte[] out = new byte[65];
        out[0] = 4;
        put(k.getW().getAffineX(), out, 1);
        put(k.getW().getAffineY(), out, 33);
        return out;
    }
    private static void put(BigInteger n, byte[] out, int at) {
        byte[] b = n.toByteArray();
        int len = Math.min(32, b.length);
        System.arraycopy(b, b.length - len, out, at + 32 - len, len);
    }
    private static PublicKey toPublic(byte[] p) throws Exception {
        if (p.length != 65 || p[0] != 4) throw new IllegalArgumentException("key");
        AlgorithmParameters a = AlgorithmParameters.getInstance("EC");
        a.init(new ECGenParameterSpec("secp256r1"));
        ECPoint w = new ECPoint(new BigInteger(1, Arrays.copyOfRange(p, 1, 33)), new BigInteger(1, Arrays.copyOfRange(p, 33, 65)));
        return KeyFactory.getInstance("EC").generatePublic(new ECPublicKeySpec(w, a.getParameterSpec(ECParameterSpec.class)));
    }
}
