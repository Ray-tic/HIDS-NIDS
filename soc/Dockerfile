FROM alpine:3.19
RUN apk add --no-cache suricata rsyslog tcpdump nano wget unzip net-snmp-tools gcompat libc6-compat
RUN apk add --no-cache suricata-update || true
RUN mkdir -p /var/lib/suricata/rules && \
    (suricata-update --no-merge 2>/dev/null || true) && \
    (cat /var/lib/suricata/rules/emerging-scan.rules \
         /var/lib/suricata/rules/emerging-dos.rules \
         /var/lib/suricata/rules/emerging-icmp_info.rules \
         2>/dev/null > /var/lib/suricata/rules/base.rules || true) && \
    touch /var/lib/suricata/rules/base.rules

RUN wget -O /tmp/alloy.zip https://github.com/grafana/alloy/releases/download/v1.22.0/alloy-linux-amd64.zip && \
    cd /tmp && unzip alloy.zip && mv alloy-linux-amd64 /usr/local/bin/alloy && chmod +x /usr/local/bin/alloy && \
    rm -rf /tmp/alloy*

COPY local.rules /etc/suricata/local.rules
COPY rsyslog.conf /etc/rsyslog.conf
COPY config.alloy /etc/alloy/config.alloy
COPY snmp_modules.yml /etc/alloy/snmp_modules.yml
COPY start.sh /start.sh
CMD ["sh","/start.sh"]
