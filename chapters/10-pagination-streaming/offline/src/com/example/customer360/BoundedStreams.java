package com.example.customer360;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/** Single pass; caller owns stream closure and any partial destination on failure. */
public final class BoundedStreams {
    private BoundedStreams() {}
    /** Only for a known, pre-authorized local path selected by the caller. */
    public static InputStream openTrainingExport(Path approvedFile) throws IOException {
        return Files.newInputStream(approvedFile);
    }

    public static long copy(InputStream in, OutputStream out, long maxBytes) throws IOException {
        if (maxBytes < 0) throw new IllegalArgumentException("Negative size limit");
        byte[] buffer = new byte[8192];
        long written = 0;
        while (written < maxBytes) {
            int n = in.read(buffer, 0, (int)Math.min(buffer.length, maxBytes - written));
            if (n == -1) return written;
            if (n == 0) throw new IOException("Input made no progress");
            out.write(buffer, 0, n);
            written += n;
        }
        if (in.read() != -1) throw new IOException("Stream exceeds byte limit");
        return written;
    }
}
