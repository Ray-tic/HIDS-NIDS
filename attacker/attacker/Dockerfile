FROM alpine:3.19
RUN echo "https://dl-cdn.alpinelinux.org/alpine/v3.19/community" >> /etc/apk/repositories && \
    apk update
RUN apk add --no-cache nmap nmap-scripts hydra tcpdump iperf3 \
    openssh-client netcat-openbsd curl bind-tools iputils \
    net-snmp-tools python3 py3-pip nano sshpass
RUN pip install --no-cache-dir --break-system-packages scapy || true
RUN mkdir -p /root/.ssh /wordlists && \
    printf 'admin\nroot\ncisco\npassword\n123456\nadmin123\nAdmin#2025\n' > /wordlists/pass.txt && \
    printf 'Host *\n KexAlgorithms +diffie-hellman-group14-sha1\n HostKeyAlgorithms +ssh-rsa\n Ciphers +aes128-cbc\n MACs +hmac-sha1\n StrictHostKeyChecking no\n' > /root/.ssh/config
CMD ["sh","-c","exec sh"]
