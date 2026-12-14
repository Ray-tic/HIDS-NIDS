# Projet GRS : HIDS/NIDS (Thème 1), journal de travail

*Mis à jour le 04/11/2026. Matériel : Lenovo LOQ 15IAX9, 8 Go de RAM. VMware Workstation Pro + GNS3 2.2.59 (Windows).*

## 1. État actuel : validé

- R1 (c7200, 256 Mo) : `FastEthernet0/0 = 192.168.171.2/24`
- Ping R1 → `192.168.171.1` (adaptateur VMnet1 de Windows) : **100 % de réussite**
- Cloud sur la **GNS3 VM**, interface **eth1**, reliée à **R1 Fa0/0**
- GNS3 VM : 2 Go de RAM, 2 vCPU, Carte réseau 1 = NAT, **Carte réseau 2 = VMnet1 (Hôte uniquement)**

**Prochaine étape :** configurer R2 et R3 (liaisons, OSPF, DHCP), puis la VM SOC.

## 2. Ce qui a fonctionné (à refaire à l'identique si besoin)

1. Le Cloud est placé sur le serveur **GNS3 VM** (et non sur RayLOQ/Windows).
2. Dans Cloud → Configure, on ne garde que **eth1** (supprimer eth0).
3. Câble : Cloud (eth1) ↔ R1 **FastEthernet0/0**.
4. Sur R1 :
   ```
   enable
   configure terminal
   interface FastEthernet0/0
    ip address 192.168.171.2 255.255.255.0
    no shutdown
   end
   ping 192.168.171.1
   ```
5. Règle pare-feu Windows (PowerShell administrateur), déjà créée :
   ```
   New-NetFirewallRule -DisplayName "ICMP-Lab" -Protocol ICMPv4 -IcmpType 8 -Action Allow -Profile Any
   ```

## 3. Problèmes rencontrés et causes

| Problème | Cause | Solution |
|---|---|---|
| Cloud ne liste que `eth0` / `eth1` | Cloud placé sur la GNS3 VM, qui voit ses propres cartes Linux | Normal : `eth1` = Carte réseau 2 de la GNS3 VM (VMnet1) |
| Pas de VMnet dans la liste du Cloud local | Le serveur GNS3 Windows ne listait pas les cartes VMware | `ubridge -e` les voyait ; VMnet1 est apparue après redémarrage de GNS3 |
| Ping Windows ↔ R1 sans réponse via Cloud local | Trames injectées par Npcap sur la carte VMnet1 de l'hôte non traitées | Passer par `eth1` de la GNS3 VM |
| Erreur « Cannot use a node on the GNS3 VM server… not configured » | Template ou nœud rattaché à la GNS3 VM alors qu'elle était désactivée | Réactiver la GNS3 VM (VMware) |
| `ping` : « Invalid input » | Commande tapée en mode `R1(config-if)#` | Le `ping` se tape en mode `R1#`, après `end` |
| `show ip address brief` invalide | Mauvaise commande | `show ip interface brief` |
| Config perdue après redémarrage | Non sauvegardée (flash non formatée) | `write memory`, Ctrl+S dans GNS3, ne pas Stop R1 inutilement |
| Avertissement disque < 10 % libre | C: presque plein | Libérer de l'espace avant la VM SOC |
| « This file system device reports an error » | Flash du c7200 non formatée | Sans gravité |
| `%SYS-3-CPUHOG … Crypto CA` | Génération de clé RSA lente dans Dynamips | Attendre la fin |

## 4. Réglages GNS3 et routeur (référence)

- Image : `c7200-adventerprisek9-mz.153-3.XB12.image` (k9 : SSH et IPsec possibles)
- Slots : 0 `C7200-IO-FE`, 1 `PA-FE-TX`, 2 `PA-4T+`
- NPE-400, midplane vxr, Idle-PC valide (`0x60630d08`), mmap et sparse memory cochés
- Console : Telnet (Solar-PuTTY)
- Lancer GNS3 en administrateur. Si la fenêtre « Please choose a server » apparaît : choisir **GNS3 VM** pour le Cloud et les routeurs de cette topologie.
- GNS3 VM : même version que l'interface (**2.2.59**), VT-x/EPT activé.

## 5. Plan d'adressage

### Actuel (VMnet1 = 192.168.171.0/24)

- Windows (adaptateur VMnet1) : `192.168.171.1`
- R1 Fa0/0 : `192.168.171.2`
- VM SOC (à venir) : `192.168.171.10`

### Cible du projet (à adapter à `171.x` ou à recréer sur `192.168.10/20`)

- R1 Fa1/0 `10.0.12.1/30` ↔ R2 Fa0/0 `10.0.12.2/30`
- R1 S2/0 `10.0.13.1/30` ↔ R3 S2/0 `10.0.13.2/30`
- R2 S2/0 `10.0.23.1/30` ↔ R3 S2/1 `10.0.23.2/30`
- LAN2 `172.16.20.0/24` (R2 Fa1/0, DHCP), LAN3 `172.16.30.0/24` (R3 Fa0/0)
- Loopbacks : `10.255.0.1`, `.2`, `.3`
- Les fichiers fournis (`01_cisco_configs.txt`, `02_vm_soc_setup.sh`, `docker-compose.yml`, `filebeat.yml`, `radius/`) utilisent `192.168.10.0/24` (VMnet1) et `192.168.20.0/24` (VMnet2). Pour rester sur `192.168.171.0/24`, remplacer `192.168.20.x` par `192.168.171.x`, ou recréer VMnet1 et VMnet2 dans le Virtual Network Editor.

## 6. Contrainte RAM (8 Go)

| Composant | RAM |
|---|---|
| Windows + VMware | ~3 Go |
| GNS3 VM (3 routeurs c7200) | 2 Go |
| VM Ubuntu SOC | 3 Go |

- Un seul profil Docker à la fois : `monitoring` (Zabbix + Grafana) **ou** `siem` (Elasticsearch + Kibana + Filebeat). `hids` (Wazuh manager) se combine avec `monitoring`, jamais avec `siem`.
- Avec 3 Go pour la VM SOC, limiter le heap d'Elasticsearch (`-Xms512m -Xmx512m`) ou ne lancer que Suricata avec lui.
- Libérer de l'espace sur C: avant de créer la VM (~25 Go). Sans espace : Test 1 (R1/R2/PC en pur GNS3) et Test 2 (mini-VM Alpine sans disque).

## 7. Feuille de route

1. **Faire** : R2 et R3 (liaisons, OSPF, DHCP sur R2), `write memory` partout, Ctrl+S.
2. **Faire** : sécurité réseau (ACL, SSH, AAA RADIUS, SNMPv2c, syslog), IPsec R1↔R3 (image k9).
3. **À venir** : VM SOC Ubuntu (Docker, Suricata), routes Windows, Zabbix + Grafana.
4. **À venir** : NIDS Suricata (règles personnalisées), HIDS Wazuh, ELK (tshark → Filebeat → Elasticsearch → Kibana).
5. **À venir** : module QoS (DSCP, iperf3/Ostinato, panne et temps de convergence OSPF).
6. **À venir** : scénarios d'attaque (nmap, hydra, flood ICMP), dashboard cloud (Elastic Cloud ou Grafana Cloud, une seule option).
7. **À venir** : démo (scénario unique de bout en bout), rapport (plan du cours : sommaire, figures, introduction, présentation, cahier des charges, réalisation, conclusion, bibliographie, annexes).

## 8. Commandes de vérification utiles

```
show ip interface brief
show arp
show ip ospf neighbor
show ip route
show interfaces fastethernet 0/0 | include packets output
show snmp
show crypto isakmp sa
```

Windows : `ipconfig`, `ping`, `"C:\Program Files\GNS3\ubridge\ubridge.exe" -e`

## 9. Rappels

- Sauvegarder les configs : `write memory` sur chaque routeur, puis Ctrl+S dans GNS3.
- Snapshots de la VM SOC avant chaque phase.
- Ne pas lancer `monitoring` et `siem` ensemble.
- Mots de passe de laboratoire du plan (à changer pour un rendu final) : `admin / Admin#2026`, SNMP `grs2026`, RADIUS `RadSecret26`, IPsec `IpsecKey26`.
