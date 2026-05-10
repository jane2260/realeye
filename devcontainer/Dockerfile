FROM debian:bookworm-slim

COPY install.sh /app/install.sh

WORKDIR /app

# Install dependencies with clear output
RUN echo "📦 Installing system dependencies..." && \
    apt-get update && apt-get install -y --no-install-recommends \
    bash git curl wget unzip tzdata openssl ca-certificates python3 \
    && echo "✅ Dependencies installed successfully" \
    && rm -rf /var/lib/apt/lists/*

# Setup and configure xray
RUN echo "⚙️  Running installation script..." && \
    chmod +x /app/install.sh && /app/install.sh && \
    echo "✅ Installation completed successfully"

COPY config.json /etc/config.json

# Copy the keep-alive server
COPY keepalive.py /app/keepalive.py

# Create startup script
RUN echo '#!/bin/bash' > /app/startup.sh && \
    echo 'echo ""' >> /app/startup.sh && \
    echo 'echo "╔════════════════════════════════════════════════════════════╗"' >> /app/startup.sh && \
    echo 'echo "║          🚀 G2RAY - XRAY SERVICE INITIALIZED 🚀           ║"' >> /app/startup.sh && \
    echo 'echo "╚════════════════════════════════════════════════════════════╝"' >> /app/startup.sh && \
    echo 'echo ""' >> /app/startup.sh && \
    echo 'echo "📋 Configuration:"' >> /app/startup.sh && \
    echo 'echo "   • Config File: /etc/config.json"' >> /app/startup.sh && \
    echo 'echo ""' >> /app/startup.sh && \
    echo 'echo "🔗 VLESS Connection Details:"' >> /app/startup.sh && \
    echo 'echo "   • Link: vless://550e8400-e29b-41d4-a716-446655440000@94.130.50.12:443"' >> /app/startup.sh && \
    echo 'echo "   • Encryption: none"' >> /app/startup.sh && \
    echo 'echo "   • Security: tls"' >> /app/startup.sh && \
    echo 'echo "   • Type: xhttp"' >> /app/startup.sh && \
    echo 'echo "   • Mode: packet-up"' >> /app/startup.sh && \
    echo 'echo "   • SNI: ${CODESPACE_NAME}-443.app.github.dev"' >> /app/startup.sh && \
    echo 'echo ""' >> /app/startup.sh && \
    echo 'echo "🔆 Keep-Alive Server:"' >> /app/startup.sh && \
    echo 'echo "   • Wake URL : https://${CODESPACE_NAME}-8080.app.github.dev/wake"' >> /app/startup.sh && \
    echo 'echo "   • Status   : https://${CODESPACE_NAME}-8080.app.github.dev/status"' >> /app/startup.sh && \
    echo 'echo "   • Duration : 15 minutes per request"' >> /app/startup.sh && \
    echo 'echo ""' >> /app/startup.sh && \
    echo 'echo "✨ Service is running and ready to accept connections..."' >> /app/startup.sh && \
    echo 'echo ""' >> /app/startup.sh && \
    echo '# Start keep-alive server in background' >> /app/startup.sh && \
    echo 'python3 /app/keepalive.py &' >> /app/startup.sh && \
    echo 'KEEPALIVE_PID=$!' >> /app/startup.sh && \
    echo 'echo "🔆 Keep-alive server started (PID: $KEEPALIVE_PID)"' >> /app/startup.sh && \
    echo '' >> /app/startup.sh && \
    echo '# Start xray (foreground - this keeps the container alive)' >> /app/startup.sh && \
    echo 'exec /usr/local/bin/xray -c /etc/config.json' >> /app/startup.sh && \
    chmod +x /app/startup.sh

EXPOSE 443 8080

CMD ["/app/startup.sh"]
