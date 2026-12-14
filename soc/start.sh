#!/bin/sh
cat /var/lib/suricata/rules/base.rules /etc/suricata/local.rules > /var/lib/suricata/rules/soc.rules
rsyslogd
sleep 5
suricata -c /etc/suricata/suricata.yaml -S /var/lib/suricata/rules/soc.rules \
  --af-packet=eth0 --set vars.address-groups.HOME_NET="[192.168.171.0/24,10.0.0.0/8,172.16.0.0/16]" -D
/usr/local/bin/alloy run /etc/alloy/config.alloy --storage.path=/var/lib/alloy --server.http.listen-addr=0.0.0.0:12345 &
exec sh
