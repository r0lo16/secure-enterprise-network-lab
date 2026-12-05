# 12 — Lab B: DNS, DMZ, Juice Shop i Web Detection — 2026-12-05

## 1. Streszczenie i status odbioru

Data: 2026-12-05. Wszystkie czasy zdarzeń poniżej w UTC (Warszawa: UTC+1). Źródło: wyniki CLI, fragmenty filterlog i EVE JSON przekazane przez operatora w rozmowie; nie wykonano niezależnego dostępu do hosta. Raport obejmuje dzisiejszy przyrost oraz wskazuje wcześniejsze raporty, nie zastępuje historii.

Wdrożono CT213 DNS (dnsmasq), trzy własne sygnatury Suricata, CT214 OWASP Juice Shop w osobnej DMZ, polityki minimalnego dostępu, DNS dla klientów i tymczasowy dostęp przeglądarkowy przez SSH/PVE/CT211. Potwierdzono HTTP 200, kontrolowane przepływy PF allow/block, alerty HTTP i DNS z surowego EVE JSON oraz test przed/po zmianie reguły. Ostatni alert SID 9000212 o 09:53:26.602969. SOC, IPS, rzeczywiste scenariusze ataków, automatyzacja i pełny odbiór projektu są otwarte.

## 2. Potrzeba biznesowa i model zagrożeń

| Potrzeba | Ryzyko | Rozwiązanie | Kryterium odbioru |
|---|---|---|---|
| Dostępność usługi webowej dla użytkownika | Blokada poprawnego ruchu przez źle skonfigurowany firewall | Jawny allow TCP/3000 z autoryzowanego klienta | HTTP 200 po IP i DNS |
| Izolacja aplikacji narażonej na atak | Przejęcie aplikacji i ruch lateralny do serwerów, użytkowników lub zarządzania | Dedykowana DMZ, routing przez PF, default deny | Log block,in dla prób do konkretnych chronionych usług |
| Kontrola DNS | Niekontrolowany resolver, wyciek zapytań i niespójne nazwy | Wewnętrzny dnsmasq bez upstream, dedykowane allow TCP/UDP 53 | Lokalna odpowiedź A, odmowa zewnętrznych nazw |
| Widoczność bezpieczeństwa | Brak dowodu co przepuścił firewall i co wykrył IDS | PF logging, Suricata PCAP IDS, własne SID i EVE JSON | Korelacja czasu, IP, portu, sygnatury i wyniku aplikacji |
| Bezpieczne zarządzanie i demonstracja | Publiczna ekspozycja podatnej aplikacji lub ominięcie segmentacji | Loopback SSH forwarding + socat + CT211 | Przeglądarka działa; PF widzi źródło CT211 |
| Powtarzalność i kontrola zmian | Utrata konfiguracji, problemy po aktualizacji, błędy ręczne | Kopie plików, walidacja przed restartem, testy regresji, Git | Zapis komend, stanu, dowodów i rollbacku |

Zasady: least privilege, default deny, defense in depth, oddzielenie management plane od data plane, ograniczenie blast radius, kontrolowana instalacja offline, audyt zmian. To demonstracja kontroli technicznych, nie certyfikacja ISO 27001, dowód pełnego bezpieczeństwa, formalny pentest ani gotowa produkcyjna architektura HA. Przyszłe scenariusze MITRE ATT&CK wymagają rzeczywistej symulacji i dowodów; obecne markery nie potwierdzają technik T1190/T1071 ani skuteczności blokowania exploitów. Nie wystawiać Juice Shop, Kali ani żadnego podatnego endpointu do internetu. Lab A i Lab B pozostają technicznie odseparowane.

## 3. Architektura AS-IS

| Strefa | Bridge | Interfejs OPNsense / gateway | Urządzenia |
|---|---|---|---|
| CLIENT | vmbr110 | vtnet1 / 10.77.10.1/24 | CT211 labb-client 10.77.10.10 |
| SERVER | vmbr120 | vtnet2 / 10.77.20.1/24 | CT212 labb-www 10.77.20.10:80; CT213 labb-dns 10.77.20.20:53 |
| DMZ | vmbr150 | vtnet3 (opt3) / 10.77.40.1/24 | CT214 labb-app 10.77.40.10:3000 |
| MGMT | vmbr130 | vtnet0 / 10.77.99.1/30 | PVE 10.77.99.2/30 |
| SOC — plan | vmbr140 (nie potwierdzono utworzenia) | plan 10.77.30.1/24 | CT215 plan 10.77.30.10 |
| Sieć hosta (poza Lab B) | vmbr0 | brak NIC OPNsense do vmbr0 | PVE management; CT100/101 bez zmian |

```text
MacBook :3000 (loopback)
    | SSH -L
PVE :13000 (loopback; socat + pct exec)
    | nc w CT211
CLIENT 10.77.10.10 --- vmbr110 --- vtnet1
                                     |
                       OPNsense VM210 / PF / Suricata IDS
                           |           |            |
                      vtnet2       vtnet3        vtnet0
                      SERVER       DMZ           MGMT
                      vmbr120      vmbr150       vmbr130
                       |  |           |              |
                  WWW .10 DNS .20    APP .10      PVE .2
                  10.77.20.0/24    10.77.40.0/24 10.77.99.0/30
```

Brak dedykowanego WAN/default route w przedstawionej tabeli routingu OPNsense. Ruch między strefami przechodzi przez PF. Ruch wewnątrz jednego bridge (np. CT212–CT213) nie przechodzi przez routowany firewall; nie deklarujemy pełnej mikrosegmentacji. Suricata obserwuje CLIENT/vtnet1, nie wszystkie interfejsy. DNS i app nie są bezpośrednio podpięte do vmbr0. SSH PVE jest ścieżką uprzywilejowaną i musi być chronione.

| ID | CPU | RAM | Dysk | Stan |
|---|---|---|---|---|
| VM210 OPNsense 26.7 / Suricata 8.0.6 | 2 | 4 GiB | 12 GiB | running |
| CT211 Debian | 1 | 256 MiB | 2 GiB | running |
| CT212 Debian | 1 | 512 MiB | 2 GiB | running |
| CT213 Debian 12 | 1 | 256 MiB + swap 128 MiB | 2 GiB | running |
| CT214 Debian 12 | 2 | 1536 MiB + swap 512 MiB | 6 GiB | running |
| VM105 Kali | — | 4096 MiB | 32 GiB | stopped w ostatniej inwentaryzacji |
| CT215 SOC | plan 2 | plan 2048 MiB + swap 512 | plan 6 GiB | nie wdrożono |

Host PVE 8.4.14, Debian 12 bookworm, amd64, Intel i5-6500T 4c/4t. O 08:54 (przed uruchomieniem APP) RAM 11 GiB total, 5.6 GiB available, swap 256 KiB used; local-lvm 67,031,040 KiB total, 39,112,611 used, 27,918,428 available (58.35%). SMB backup 99.66% — nie używać bez zwolnienia przestrzeni. O 09:41 CT214 service memory 188.8 MiB (systemd), free wykazało 1.4 GiB available (inne metryki, moment pomiaru). Po wdrożeniu APP wymagana nowa inwentaryzacja hosta przed SOC. Thin provisioning to logiczna alokacja, nie gwarantowana fizyczna przestrzeń.

## 4. Konwencje operacyjne i inwentaryzacja

Poniższe bloki są oczyszczone z promptów terminala i powtórzeń. Komendy potwierdzone w logach oznaczono jako wykonane; odtworzone konfiguracje oznaczono jako runbook, a nie dosłowny eksport. Nie uruchamiać ponownie poleceń tworzących istniejące zasoby. Przed zmianami sprawdzić ID, backup, dostęp przez konsolę i pojemność. Na PVE: Linux root@pve, pct/qm; w OPNsense: FreeBSD menu 8 Shell, potem sh; na MacBooku: lokalny terminal. Nie wklejać promptów #, > ani wyniku resolv.conf jako poleceń.

PVE, odczyt:
```bash
hostname
uname -s
uname -m
cat /etc/os-release
free -h
pvesm status
lvs -o lv_name,lv_size,data_percent,metadata_percent
pct list
qm list
pveam list local
ip -br addr
cat /etc/network/interfaces
ls -la /etc/network/interfaces.d/
bridge link
qm config 210 | grep '^net'
```

pct zarządza LXC; qm VM; pvesm pokazuje dostępność storage; lvs sprawdza realne użycie puli i metadanych; free -h pole available uwzględnia odzyskiwalny cache. vmbr to wirtualny przełącznik L2. ifconfig i netstat na FreeBSD nie są odpowiednikiem zarządzania LXC. Używać command -v pct jako guard; command jest builtin, więc w kontenerze: pct exec 211 -- sh -c 'command -v dig'. set -e zatrzymuje skrypt przy nieobsłużonym błędzie, więc oczekiwane timeouty testować osobno lub jawnie obsłużyć. set -o pipefail nie jest przenośne do użytego sh.

## 5. Audyt Suricata i ryzyko nadpisań (stan początkowy)

Wcześniejsza reguła znajdowała się w /usr/local/etc/suricata/opnsense.rules/labb-ids-test.rules. installed_rules.yaml wskazywał OPNsense.rules, a conf.d/99-labb.yaml nadpisywał listę rule-files. Suricata 8.0.6 RELEASE, IDS PCAP na vtnet1. Przegląd installRules.py potwierdził czyszczenie nieużywanych .rules w katalogu docelowym; list_local w rulecache.py skanuje źródłowy katalog rules; rule-updater.py może usuwać nieznane/niewybrane pliki. GUI User defined rules udostępniało SSL fingerprint, nie pełne http.uri. Nie wdrożono oficjalnego feedu niestandardowego; obsługa lokalnego transportu w downloader nie została potwierdzona. OPNsense.rules miał tylko nagłówek auto-generated (97 B).

OPNsense — wykonana kopia 04.12 oraz przydatne odczyty:
```sh
mkdir -p /root/labb-ids-backup-20261204
cp -p /usr/local/etc/suricata/conf.d/99-labb.yaml /root/labb-ids-backup-20261204/
cp -p /usr/local/etc/suricata/opnsense.rules/labb-ids-test.rules /root/labb-ids-backup-20261204/
sha256 /root/labb-ids-backup-20261204/*
service suricata status
suricata --build-info
suricata --dump-config -c /usr/local/etc/suricata/suricata.yaml 2>&1 | grep 'rule-files'
cat /usr/local/etc/suricata/conf.d/99-labb.yaml
ls -l /usr/local/etc/suricata/opnsense.rules/
ls -l /usr/local/opnsense/scripts/suricata/metadata/rules/
```

SHA256 kopii 99-labb.yaml: 46733fee1303a5f67b83611936fb88c1081b61318600c174cb633eed3a6fa626; starej reguły: ab1921f49c79cbb4e1b5e6eba913da777bcfa3adbdaf2c7dcc746cdc6921dead. Nie uruchamiać Download & Update Rules ani installRules.py bez planu testu i backupu. Przeniesienie własnego pliku poza katalog generowany ogranicza ryzyko jego wyczyszczenia, ale nie gwarantuje zachowania YAML ani włączenia wszystkich przyszłych feedów. Własne pliki i backup lokalny nie są kopią off-host.

## 6. CT213 — instalacja DNS offline

### 6.1 Utworzenie LXC (wykonane)

PVE:
```bash
pct create 213 \
  local:vztmpl/debian-12-standard_12.12-1_amd64.tar.zst \
  --hostname labb-dns --cores 1 --memory 256 --swap 128 \
  --rootfs local-lvm:2 \
  --net0 name=eth0,bridge=vmbr120,ip=10.77.20.20/24,gw=10.77.20.1,type=veth \
  --unprivileged 1 --onboot 0
pct start 213
pct config 213
pct exec 213 -- ip -br addr
pct exec 213 -- ip route
pct exec 213 -- free -h
```

unprivileged mapuje UID kontenera na nieuprzywilejowane UID hosta; nie zastępuje granicy VM. onboot=0 pozwala kontrolować zużycie zasobów. Adres statyczny ułatwia precyzyjne reguły. CT213 miał 14 MiB użytego RAM w pierwszym odczycie.

### 6.2 Diagnoza izolacji i zależności

```bash
pct exec 213 -- ping -c 3 -W 2 10.77.20.1
pct exec 213 -- sh -c 'command -v dnsmasq; command -v python3; command -v dig'
pct exec 213 -- cat /etc/resolv.conf
pct exec 213 -- apt-cache policy dnsmasq dnsutils
pct exec 213 -- ping -c 2 -W 2 1.1.1.1
pct exec 213 -- timeout 5 getent hosts deb.debian.org
pct exec 213 -- ip neigh
pct exec 213 -- ss -lntup
pct exec 213 -- apt-get -s install dnsmasq
apt-cache policy dnsmasq dnsmasq-base
getent ahosts deb.debian.org
```

Wynik: ICMP do gateway i internetu zablokowany (później potwierdzony PF); ARP gateway STALE z MAC, czyli istniejąca informacja sąsiedzka, nie błąd routingu sam w sobie. Python/dig dostępne; brak dnsmasq. DNS odziedziczone z hosta nieosiągalne. PVE może rozwiązywać deb.debian.org, oba systemy Debian12, ale cache CT wskazywał u1, host u2. Symulacja APT wskazała pięć pakietów. Nie zmieniano routingu ani repozytoriów hosta.

### 6.3 Pobranie i transfer (wykonane)

```bash
(
set -e
DIR=$(mktemp -d /var/tmp/labb-dns.XXXXXX)
cd "$DIR"
apt-get download dnsmasq dnsmasq-base dns-root-data libnetfilter-conntrack3 libnfnetlink0
sha256sum *.deb
CTDIR=$(pct exec 213 -- mktemp -d /root/labb-dns.XXXXXX)
for file in *.deb; do
  pct push 213 "$file" "$CTDIR/$file"
done
pct exec 213 -- systemctl mask dnsmasq.service
echo "$DIR / $CTDIR"
)
```

apt-get download pobiera, nie instaluje na PVE. pct push kopiuje bez sieci gościa. Maskowanie zapobiega startowi z domyślną konfiguracją. Pobrano 626 kB; ostrzeżenie unsandboxed as root wynikało z katalogu mktemp niedostępnego dla _apt, nie z niepowodzenia pobrania. Pierwsze apt-get --no-download -y install /root/labb-dns.AwL72p/*.deb zakończyło się Unable to fetch some archives; przyczyny mechanizmu APT nie dowiedziono. Nie otwierano internetu dla CT.

Naprawa — wykonane na PVE:
```bash
pct exec 213 -- ls -lh /root/labb-dns.AwL72p/
pct exec 213 -- sh -c 'sha256sum /root/labb-dns.AwL72p/*.deb'
pct exec 213 -- sh -c 'dpkg -i /root/labb-dns.AwL72p/*.deb'
pct exec 213 -- dpkg --audit
pct exec 213 -- dnsmasq --version
pct exec 213 -- dpkg -l dnsmasq dnsmasq-base
pct exec 213 -- systemctl is-enabled dnsmasq
```

dpkg instaluje wskazane lokalne pliki bez rozwiązywania/pobierania brakujących zależności. dpkg --audit pusty; pakiety ii, dnsmasq 2.90-4~deb12u2, usługa masked zgodnie z zamiarem. Masked/preset warning podczas dpkg nie oznacza nieudanej instalacji. Sumy na PVE i CT zgodne:
```text
a523f34bca8dc758e7c5cbef96b7fa47a6423e49ceb4b68d7cdccd533c847945  dnsmasq_2.90-4~deb12u2_all.deb
77f56034a23b200c9787d3d9b423030a1e95618f476e011d988daacc19919bc1  dnsmasq-base_2.90-4~deb12u2_amd64.deb
663f47552c4c3e146a9361e67d9289d6306e151c7e903df30d66b26b3e299b55  dns-root-data_2024071801~deb12u1_all.deb
65f1539238f60fcc85d115acd640474f45c77bfddcf402eb7d75965a783c2bc8  libnetfilter-conntrack3_1.0.9-3_amd64.deb
ae5cbba417ea48f34c1f72c27e8146a81f20614c1296bca2cd7234c8215fddcc  libnfnetlink0_1.0.2-2_amd64.deb
```

SHA zgodna na obu końcach potwierdza integralność transferu, nie samodzielny audyt łańcucha dostaw. Historyczny katalog PVE /var/tmp/labb-dns.02cMGT.

### 6.4 Konfiguracja DNS i testy

Runbook odtwarzający zamierzoną konfigurację /etc/dnsmasq.conf na CT213 (pełny rzeczywisty cat pliku nie został przekazany; potwierdzono zachowanie i dopisanie shop):
```ini
interface=eth0
bind-interfaces
no-resolv
no-hosts
local=/lab.test/
host-record=www.lab.test,10.77.20.10
host-record=dns.lab.test,10.77.20.20
host-record=ids-test.lab.test,10.77.20.10
host-record=shop.lab.test,10.77.40.10
log-queries
log-facility=/var/log/dnsmasq.log
```

interface/bind ograniczają nasłuch do interfejsów, no-resolv pomija resolv.conf, no-hosts pomija automatyczne rekordy hosts, local nie przekazuje strefy dalej, host-record tworzy lokalne wpisy, log-queries i log-facility zapewniają audyt. Obserwowane listenery obejmowały 127.0.0.1, 10.77.20.20, ::1 i link-local IPv6 eth0 na UDP/TCP 53. Nie twierdzimy, że usługa jest IPv4-only. Brak DHCP/TFTP listenerów w dostarczonym ss.

PVE — rzeczywiście wykonane:
```bash
pct exec 213 -- dnsmasq --test
pct exec 213 -- systemctl unmask dnsmasq
pct exec 213 -- systemctl enable --now dnsmasq
pct exec 213 -- systemctl status dnsmasq --no-pager
pct exec 213 -- ss -lntup
pct exec 213 -- dig @10.77.20.20 www.lab.test +short
pct exec 213 -- dig @10.77.20.20 www.lab.test +tcp +short
pct exec 213 -- dig @10.77.20.20 ids-test.lab.test +short
pct exec 213 -- dig @10.77.20.20 google.com +time=2 +tries=1
pct exec 213 -- tail -n 20 /var/log/dnsmasq.log
```

DNS syntax check OK, systemd active/enabled, PID636 od 08:33:56. A www i ids-test = 10.77.20.10, google.com REFUSED EDE14 Not Ready. Ostrzeżenie no upstream servers configured jest zgodne z zamierzoną izolacją. Locale en_US.UTF-8 warning nie uniemożliwił startu. +tcp wymusza TCP, +time/+tries ograniczają oczekiwanie, @ wskazuje konkretny resolver i omija systemowe resolv.conf. REFUSED to odpowiedź DNS, nie blokada pakietu PF.

## 7. Kontrola dostępu DNS — przed/po

OPNsense GUI Firewall → Rules → CLIENT: Pass, IPv4, TCP/UDP, source host 10.77.10.10, destination host 10.77.20.20, destination port DNS 53, Log enabled; Apply. Opis zalecany LABB_ALLOW_CLIENT_DNS (dokładna nazwa GUI nie zachowana). Nie otwierać any→any. PF działa stanowo, ruch odpowiedzi dopuszczany istniejącym stanem.

PVE — ten sam test przed i po:
```bash
pct exec 211 -- dig @10.77.20.20 www.lab.test +time=2 +tries=1
pct exec 211 -- dig @10.77.20.20 www.lab.test +tcp +time=2 +tries=1
pct exec 211 -- dig @10.77.20.20 ids-test.lab.test +short
pct exec 211 -- dig @10.77.20.20 google.com +time=2 +tries=1
pct exec 211 -- nc -n -vz -w 3 10.77.20.20 22
pct exec 213 -- tail -n 20 /var/log/dnsmasq.log
```

Przed: 08:34:39 UDP block oraz 08:34:42 TCP block, timeout. Po: 08:42:11–12 dig NOERROR/10.77.20.10 po UDP i TCP, query time 1ms; dnsmasq zarejestrował źródło 10.77.10.10. 08:42:14 google.com REFUSED; SSH timeout i świeże PF block 08:42:15–17. UUID reguły pass b6e07a6d-032d-4125-ac23-6ac3e1740686. pfctl -vvsr pokazał @67 TCP i @68 UDP z niezerowymi liczbami pakietów oraz state creations. Numery reguł są dynamiczne; UUID stabilniejszy dla korelacji.

OPNsense — troubleshooting:
```sh
date
ls -lht /var/log/filter/
grep '10.77.20.20' "/var/log/filter/filter_$(date +%Y%m%d).log" | tail -n 25
pfctl -vvsr | grep -B 3 -A 8 '10.77.20.20'
pgrep -lf filterlog
pgrep -lf syslog
ifconfig pflog0
service suricata status
```

Ważne odkrycie: latest.log wskazywał na filter_20261204.log mimo obecności rosnącego filter_20261205.log. Tak samo w katalogu Suricata latest.log wskazywał poprzedni dzień. Nie stwierdzono przyczyny błędnego symlinku, nie zmieniano go ręcznie. Czytać bieżący datowany plik; timestamp UTC. ALTQ not supported to komunikat o kolejkowaniu, nie błąd filtrowania. filterlog/syslog-ng działały; same flagi pflog0 nie przesądzają awarii.

## 8. Migracja sygnatur i detekcja DNS

OPNsense — wykonane:
```sh
mkdir -p /usr/local/etc/suricata/labb-custom
chmod 750 /usr/local/etc/suricata/labb-custom
cp -p /usr/local/etc/suricata/opnsense.rules/labb-ids-test.rules \
  /usr/local/etc/suricata/labb-custom/labb.rules
cat >> /usr/local/etc/suricata/labb-custom/labb.rules <<'EOF'

alert dns 10.77.10.10 any -> 10.77.20.20 53 (msg:"LABB DETECT DNS test domain"; flow:to_server; dns.query; content:"ids-test.lab.test"; nocase; startswith; endswith; sid:9000211; rev:1;)
EOF
sha256 /usr/local/etc/suricata/labb-custom/labb.rules
suricata -T -c /usr/local/etc/suricata/suricata.yaml \
  -S /usr/local/etc/suricata/labb-custom/labb.rules
```

SHA256 dwuregulowego pliku: b66d145381367914acfdfdafd9818453af499701568121793bea3dda57f1b2ca. -T sprawdza konfigurację, -S testuje wyłącznie wskazany plik, dlatego samo powodzenie testu NIE aktywuje reguły. Pierwsza próba DNS i HTTP o 08:49 miała HTTP alert, ale nowa sygnatura DNS nie była włączona — dump-config wskazał stary plik, proces PID77416 z 03.12. Konieczna zmiana include i restart.

Końcowy zaobserwowany stan /usr/local/etc/suricata/conf.d/99-labb.yaml:
```yaml
%YAML 1.1
---
rule-files:
  - OPNsense.rules
  - /usr/local/etc/suricata/labb-custom/labb.rules
```

Runbook aktywacji (odtworzenie; końcowy YAML i nowy PID90046 potwierdzone, nie cały transcript edycji):
```sh
cp -p /usr/local/etc/suricata/conf.d/99-labb.yaml /root/99-labb-before-migration.yaml
# Wprowadź powyższy YAML do 99-labb.yaml.
suricata -T -c /usr/local/etc/suricata/suricata.yaml --init-errors-fatal
suricata --dump-config -c /usr/local/etc/suricata/suricata.yaml 2>&1 | grep rule-files
configctl ids restart
service suricata status
```

Walidacja bez -S sprawdza pełną listę. --init-errors-fatal nie pozwala ignorować błędów inicjalizacji. configctl wywołuje akcję zarządzaną OPNsense. Backup pozwala wrócić do wcześniejszego YAML i pliku po nieudanej walidacji. Nie wykonywać przy nieznanym stanie plików. Powtarzające się rule-files redefined i manual overwrites pozostają ryzykiem, a nie dowodem usunięcia problemu.

PVE — retest 08:51:
```bash
date -u
pct exec 211 -- dig @10.77.20.20 www.lab.test +short
pct exec 211 -- dig @10.77.20.20 ids-test.lab.test +short
pct exec 211 -- dig @10.77.20.20 ids-test.lab.test +tcp +short
pct exec 211 -- sh -c 'printf "GET /ids-test HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" | nc -n -w 5 10.77.20.10 80'
pct exec 211 -- nc -n -vz -w 3 10.77.20.10 22
```
OPNsense:
```sh
grep '"signature_id":9000211' /var/log/suricata/eve.json | tail -n 5
grep '"signature_id":9000210' /var/log/suricata/eve.json | tail -n 5
```

EVE: 08:51:07.597571 UDP src42273; 08:51:08.482268 TCP src35125, oba SID9000211, DNS request A ids-test.lab.test, allowed; 08:51:09.363979 SID9000210 src37802 HTTP/ids-test status200. Zwykła nazwa www zwróciła ten sam adres, bez odpowiadającego jej alertu w pokazanych wynikach. Pełna kontrola negatywna powinna porównać liczbę alertów w ograniczonym przedziale czasowym. Reguła DNS używa parsera dns.query, nocase, startswith+endswith do dokładnego dopasowania nazwy, flow:to_server kierunek zapytania. Nie wykrywa dowolnego DNS tunnelingu.

## 9. CT214 — instalacja aplikacji offline

### 9.1 Utworzenie kontenera

Stan potwierdzony: Debian12 amd64 unprivileged, 2 cores, 1536 RAM, 512 swap, 6G local-lvm, onboot0, DNS 10.77.20.20/search lab.test. Początkowo vmbr120/10.77.20.30, później przeniesiony do DMZ PRZED uruchomieniem aplikacji. Runbook odtworzeniowy początkowego CT (pełny transcript create nie zachowany):
```bash
pct create 214 local:vztmpl/debian-12-standard_12.12-1_amd64.tar.zst \
  --hostname labb-app --cores 2 --memory 1536 --swap 512 \
  --rootfs local-lvm:6 --unprivileged 1 --onboot 0 \
  --nameserver 10.77.20.20 --searchdomain lab.test \
  --net0 name=eth0,bridge=vmbr120,ip=10.77.20.30/24,gw=10.77.20.1,type=veth
pct start 214
pct status 214
pct exec 214 -- getent hosts www.lab.test
```
Przy odtwarzaniu od zera preferować docelowy vmbr150 od razu, po przygotowaniu DMZ; stara lokalizacja jest historią. Nie uruchamiać na istniejącym CT214.

### 9.2 Pobranie Node i Juice Shop

Wykonano na PVE (nie w OPNsense). Wersje zaobserwowane, nie deklaracja aktualności: Node v24.23.0, npm 11.21.3, Juice Shop 20.5.0. Poniżej historyczna metoda dynamiczna wyboru release, a do identycznego odtworzenia użyć zapisanych wersji i sum. Prebuilt release zawierał node_modules zgodne z Linux x64 Node24; nie używano Dockera ani npm install w odizolowanym CT.

```bash
(
set -e
[ "$(uname -s)" = Linux ] && command -v pct >/dev/null || exit 1
DIR=/var/tmp/labb-juice-shop
mkdir -p "$DIR"
cd "$DIR"
curl -fL https://nodejs.org/dist/latest-v24.x/SHASUMS256.txt -o SHASUMS256.txt
NODE_FILE=$(awk '$2 ~ /-linux-x64.tar.xz$/ {print $2; exit}' SHASUMS256.txt)
test -n "$NODE_FILE"
curl -fL "https://nodejs.org/dist/latest-v24.x/$NODE_FILE" -o "$NODE_FILE"
grep " $NODE_FILE$" SHASUMS256.txt | sha256sum -c -
curl -fL https://api.github.com/repos/juice-shop/juice-shop/releases/latest -o release.json
JUICE_URL=$(python3 -c 'import json; d=json.load(open("release.json")); print(next(a["browser_download_url"] for a in d["assets"] if a["name"].endswith("_node24_linux_x64.tgz")))')
curl -fL "$JUICE_URL" -o juice-shop.tgz
ls -lh "$DIR"
sha256sum "$NODE_FILE" juice-shop.tgz
)
```

curl -f kończy błędem HTTP, -L podąża za redirect, -o zapisuje do pliku; JSON API pozwala wybrać asset architektury/ABI bez zgadywania. Node sprawdzono względem SHASUMS256 z tego samego serwera (nie podpis GPG). Juice Shop lokalna suma została wyliczona, nie zweryfikowano niezależnej sumy/podpisu producenta. URL zaobserwowanego wydania: https://github.com/juice-shop/juice-shop/releases/download/v20.5.0/juice-shop-20.5.0_node24_linux_x64.tgz . Pobrano ~91 MiB.

```text
2fc22187ff0f84142061112bb34fa8e1f5161172f0735b8aa98ba45917fa2369  node-v24.23.0-linux-x64.tar.xz
555199de5c06cbc7eae3dbbe9d7d30ba37b2ef6c088ad77d6c4c08812322109d  juice-shop.tgz
```

### 9.3 Transfer, rozpakowanie i dedykowany użytkownik (wykonane)

```bash
DIR=/var/tmp/labb-juice-shop
pct exec 214 -- mkdir -p /opt/labb-install
pct push 214 "$DIR/node-v24.23.0-linux-x64.tar.xz" /opt/labb-install/node.tar.xz
pct push 214 "$DIR/juice-shop.tgz" /opt/labb-install/juice-shop.tgz
pct exec 214 -- sh -c 'cd /opt/labb-install && sha256sum -c -' <<'EOF'
2fc22187ff0f84142061112bb34fa8e1f5161172f0735b8aa98ba45917fa2369  node.tar.xz
555199de5c06cbc7eae3dbbe9d7d30ba37b2ef6c088ad77d6c4c08812322109d  juice-shop.tgz
EOF
pct exec 214 -- mkdir -p /opt/nodejs
pct exec 214 -- tar -xJf /opt/labb-install/node.tar.xz -C /opt/nodejs --strip-components=1
pct exec 214 -- /opt/nodejs/bin/node --version
pct exec 214 -- env PATH=/opt/nodejs/bin:/usr/bin:/bin npm --version
pct exec 214 -- sh -c 'id juiceshop >/dev/null 2>&1 || useradd --system --create-home --shell /usr/sbin/nologin juiceshop'
pct exec 214 -- mkdir -p /opt/juice-shop
pct exec 214 -- tar -xzf /opt/labb-install/juice-shop.tgz -C /opt/juice-shop --strip-components=1 --no-same-owner
pct exec 214 -- chown -R juiceshop:juiceshop /opt/juice-shop
pct exec 214 -- /opt/nodejs/bin/node -p "require('/opt/juice-shop/package.json').version"
pct exec 214 -- /opt/nodejs/bin/node -p "require('/opt/juice-shop/package.json').scripts.start"
pct exec 214 -- ls -ld /opt/juice-shop/node_modules
pct exec 214 -- id juiceshop
pct exec 214 -- du -sh /opt/juice-shop
pct exec 214 -- df -h /
pct exec 214 -- free -h
```

Oba transfery OK. tar -xJf XZ, -xzf gzip, -C cel, --strip-components=1 usuwa pierwszy poziom, --no-same-owner nie odtwarza właściciela z archiwum. Podgląd tar -tzf | head -n 10 dał stdout write error (head zamknął pipe); późniejsze rozpakowanie, checksums i start potwierdziły użyteczność archiwum. useradd --system/nologin ogranicza interaktywny dostęp; uid999/gid996. chown całej aplikacji umożliwia zapis danych aplikacji, ale w produkcji ograniczyć zapisy do wymaganych katalogów. Aplikacja 234M, dysk 1.1G used /4.5G avail. Nie instalowano Node na hoście.

## 10. Strefa DMZ — bridge, NIC, routing

Kontekst: podatnej aplikacji nie pozostawiamy w SERVER, ponieważ CT212/213 na tym samym L2 omijałyby PF. Wydzielono vmbr150 i czwartą kartę VM210. PVE, odtworzenie konfiguracji bridge (nie kopiować całości pliku; nie zmieniać vmbr0 ani pozostałych sieci):
```ini
# LAB B - DMZ (isolated)
auto vmbr150
iface vmbr150 inet manual
    bridge-ports none
    bridge-stp off
    bridge-fd 0
```

Runbook: w PVE GUI Node → System → Network → Create Linux Bridge vmbr150, bez fizycznego portu, adresu/gateway; zastosować świadomie, zachować dostęp konsolowy. Alternatywa CLI tylko po backupie /etc/network/interfaces i ocenie wpływu ifreload -a (może dotknąć innych interfejsów); dokładna komenda utworzenia bridge nie została zachowana. Dodać VM210 Hardware → Network Device VirtIO bridge vmbr150, net3, firewall=0 jak inne labowe NIC; nie zastępować net0–2. Zaobserwowany MAC BC:24:11:36:0C:A3, vtnet3. OPNsense Interfaces → Assignments: nowy vtnet3, opt3, opis DMZ, enable, Static IPv4 10.77.40.1/24, brak upstream gateway, IPv6 wyłączone w dostarczonym nd6 output. Save/Apply. Sprawdzić konsolę, nie zmieniać LAN/MGMT.

OPNsense:
```sh
ifconfig -l
ifconfig -a | grep -E '^vtnet|ether|inet '
ifconfig vtnet3
netstat -rn -f inet
service suricata status
```

Routing connected 10.77.40.0/24 link#8 vtnet3, .1 lokalny lo0, pozostałe sieci 10.77.10/20/99 zachowane. vtnet3 UP/RUNNING, status active.

PVE — migracja CT214 (wykonana):
```bash
(
set -e
command -v pct >/dev/null || exit 1
ip link show vmbr150 >/dev/null
cp -a /etc/pve/lxc/214.conf "/root/214-before-dmz-$(date +%Y%m%d-%H%M%S).conf"
pct shutdown 214 --timeout 30
pct set 214 --net0 name=eth0,bridge=vmbr150,gw=10.77.40.1,hwaddr=BC:24:11:FC:2C:51,ip=10.77.40.10/24,type=veth
pct start 214
pct config 214
pct exec 214 -- ip -br addr
pct exec 214 -- ip route
bridge link show master vmbr150
)
```
MAC zachowany, nowa IP/brama; backup config przed shutdown; graceful stop zamiast kill. vmbr150 ma tap210i3 i veth214i0. ARP gateway wskazuje MAC vtnet3, ale ICMP do gateway zablokowany (PF 09:35:38–39) — prawidłowy default deny.

## 11. DMZ — firewall przed/po

W GUI OPNsense na DMZ dodać Pass IPv4 TCP/UDP source 10.77.40.10 destination 10.77.20.20 destination port 53 log enabled. Na CLIENT dodać Pass IPv4 TCP source 10.77.10.10 destination 10.77.40.10 port 3000 log enabled. Save/Apply; kolejność przed ewentualną szerszą blokadą, nie usuwać default deny ani MGMT. Dokładne etykiety GUI nie są niezależnie potwierdzone; rzeczywiste UUID i tuple w logach poniżej. Nie dodawać DMZ→any. Pozostawiono blokadę inicjowania połączeń z DMZ do WWW, CLIENT, MGMT i internetu (ICMP test).

| Interfejs wejścia | Źródło | Cel | Protokół | Polityka / dowód |
|---|---|---|---|---|
| CLIENT vtnet1 | 10.77.10.10 | 10.77.20.10 | TCP80 | pass; UUID 9cd7b8d7-c3b0-4457-9403-1209ab2c9cb5 |
| CLIENT | 10.77.10.10 | 10.77.20.10 | TCP22 | block; UUID c69d9883-a032-41a6-83f1-d93e48a9ce43 |
| CLIENT | 10.77.10.10 | 10.77.20.20 | TCP/UDP53 | pass; UUID b6e07a6d-032d-4125-ac23-6ac3e1740686 |
| CLIENT | 10.77.10.10 | 10.77.40.10 | TCP3000 | pass; UUID ab51a9a9-ac0c-4205-96e2-d343d50b99bc |
| DMZ vtnet3 | 10.77.40.10 | 10.77.20.20 | TCP/UDP53 | pass; UUID cca8f2f8-86e4-4cb8-a9c8-13c403a1066b |
| CLIENT/DMZ | testowane niedozwolone tuple | wg macierzy testów | pozostały testowany ruch | default block UUID 02f4bab031b57d1e30553ce08e0ec131 |

PVE — testy (uruchamiać niezależnie; timeout jest oczekiwany dla blokady):
```bash
pct exec 214 -- ip neigh show
pct exec 214 -- ping -c 2 -W 1 10.77.40.1
pct exec 214 -- dig @10.77.20.20 www.lab.test +time=2 +tries=1
pct exec 214 -- dig @10.77.20.20 www.lab.test +tcp +time=2 +tries=1
pct exec 214 -- nc -n -vz -w 2 10.77.20.10 80
pct exec 214 -- nc -n -vz -w 2 10.77.99.1 443
pct exec 214 -- nc -n -vz -w 2 10.77.10.10 22
pct exec 214 -- ping -c 2 -W 1 1.1.1.1
pct exec 211 -- nc -n -vz -w 3 10.77.40.10 3000
pct exec 211 -- nc -n -vz -w 3 10.77.40.10 22
```
OPNsense:
```sh
grep '10.77.40.10' "/var/log/filter/filter_$(date +%Y%m%d).log" | tail -n 25
pfctl -vvsr | grep -B 3 -A 8 '10.77.40.10'
```

Przed allow DNS: UDP block 09:37:08 i TCP block 09:38:02–03. Po: 09:39:42 UDP pass i 09:39:47 TCP pass; dig NOERROR (1 i 3ms). Przed allow APP: 09:41:54–56 CLIENT→DMZ3000 block. Po: 09:44:53 pass i HTTP200. SSH DMZ nadal block 09:44:58–09:45:00. Nie należy interpretować pass jako dowodu aplikacyjnego sukcesu bez odpowiedzi; testujemy oba poziomy.

## 12. Juice Shop — systemd (wykonane)

PVE:
```bash
pct config 214 | grep 'bridge=vmbr150'
pct exec 214 -- sh -c 'cat > /etc/systemd/system/juice-shop.service' <<'EOF'
[Unit]
Description=OWASP Juice Shop - Lab B
After=network.target

[Service]
Type=simple
User=juiceshop
Group=juiceshop
WorkingDirectory=/opt/juice-shop
Environment=NODE_ENV=production
Environment=PORT=3000
Environment=PATH=/opt/nodejs/bin:/usr/bin:/bin
ExecStart=/opt/nodejs/bin/node build/app
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
UMask=0027

[Install]
WantedBy=multi-user.target
EOF
pct exec 214 -- systemd-analyze verify /etc/systemd/system/juice-shop.service
pct exec 214 -- systemctl daemon-reload
pct exec 214 -- systemctl enable --now juice-shop
sleep 15
pct exec 214 -- systemctl status juice-shop --no-pager
pct exec 214 -- journalctl -u juice-shop -n 40 --no-pager
pct exec 214 -- ss -lntp
pct exec 214 -- free -h
```

User/Group non-root; WorkingDirectory wskazuje aplikację; ExecStart uruchamia bezpośrednio Node; Restart on-failure po 5s; NoNewPrivileges zapobiega zdobyciu dodatkowych uprawnień przez exec, PrivateTmp izoluje /tmp, UMask ogranicza prawa nowych plików. After=network.target ustala kolejność, nie gwarantuje gotowej sieci. enable --now włącza autostart usługi i startuje teraz (autostart CT w PVE nadal 0). systemd-analyze verify sprawdza składnię. Aplikacja PID365 active od 09:40:45, 22/22 entity models, dependencies satisfied, listening *:3000 od 09:40:51. SSH :22 istnieje w kontenerze, ale test z CLIENT jest blokowany przez PF. Brak curl w CT214: użyć Python zamiast instalować pakiet.

Ostrzeżenia: NODE_ENV production nie odpowiada plikowi deployment config, ale aplikacja zgłosiła config validated SUCCESS. Brak alchemy.com / API key i lokalnego LLM :11434 powoduje niedostępność wybranych challenge Web3/AI; nie otwieramy egress ani nie dodajemy kluczy. Brak ./infrastructure może ograniczać coding challenges. Nie oznacza awarii podstawowej aplikacji ani pełnej dostępności wszystkich challenge. CT214 jest celowo podatny, nie używać danych produkcyjnych.

## 13. DNS aplikacji i resolver CLIENT (wykonane)

```bash
pct exec 213 -- cp -p /etc/dnsmasq.conf /root/dnsmasq-before-juice-shop.conf
pct exec 213 -- sh -c 'grep -q "^host-record=shop.lab.test," /etc/dnsmasq.conf || echo "host-record=shop.lab.test,10.77.40.10" >> /etc/dnsmasq.conf'
pct exec 213 -- dnsmasq --test
pct exec 213 -- systemctl restart dnsmasq
pct exec 213 -- systemctl is-active dnsmasq
pct exec 211 -- dig @10.77.20.20 shop.lab.test +short
pct exec 214 -- dig @10.77.20.20 shop.lab.test +short
pct set 211 --nameserver 10.77.20.20 --searchdomain lab.test
pct config 211 | grep -E 'nameserver|searchdomain'
pct exec 211 -- cat /etc/resolv.conf
pct reboot 211
pct exec 211 -- cat /etc/resolv.conf
pct exec 211 -- timeout 5 getent hosts shop.lab.test
pct exec 211 -- python3 -c 'import urllib.request; r=urllib.request.urlopen("http://shop.lab.test:3000/", timeout=5); print("HTTP", r.status)'
```

Pierwszy grep zapobiega duplikatowi wpisu, nie koryguje starej błędnej wartości; sprawdzić dig. Przed reboot: dig @ wskazywał 10.77.40.10 z obu CT, ale /etc/resolv.conf nadal odziedziczony (search hydra i stare resolvery), getaddrinfo zwrócił Temporary failure in name resolution. Po kontrolowanym restarcie CT211 PVE wygenerował:
```text
# --- BEGIN PVE ---
search lab.test
nameserver 10.77.20.20
# --- END PVE ---
```
getent 10.77.40.10 shop.lab.test, HTTP 200. getent używa systemowego NSS, w odróżnieniu od dig @. Python timeout nie musi ograniczać całego czasu systemowego DNS; do diagnostyki zewnętrzny timeout. Nie edytowano hostowego resolv.conf. Restarty innych gości nie były potrzebne. Świeży DMZ→MGMT block,in 09:48:40–41 potwierdzono po zmianach.

## 14. Bezpieczny dostęp z MacBooka (wykonane)

PVE, diagnostyka:
```bash
pct exec 211 -- sh -c 'command -v socat; command -v nc; command -v python3; command -v sshd'
pct exec 211 -- ss -lntp
command -v socat
```
CT211 miał nc, python3, sshd; socat na PVE /usr/bin/socat. Tymczasowy przekaźnik, terminal PVE:
```bash
socat TCP-LISTEN:13000,bind=127.0.0.1,reuseaddr,fork EXEC:'pct exec 211 -- nc 10.77.40.10 3000',nofork
```
MacBook, oddzielny terminal (adres PVE z własnej sieci zarządzającej; nie publikować poza prywatnym repo):
```bash
ssh -N -L 127.0.0.1:3000:127.0.0.1:13000 root@192.168.20.10
```
Przeglądarka http://127.0.0.1:3000. bind=127.0.0.1 ogranicza nasłuch; reuseaddr pozwala szybciej wznowić listener; fork obsługuje równoległe połączenia; EXEC uruchamia nc w CT211; -N bez zdalnego shella, -L lokalne przekierowanie. Oba terminale muszą działać; zakończyć Ctrl+C. To rozwiązanie demonstracyjne, nie stały reverse proxy; lokalni użytkownicy hosta z dostępem do loopback mogą użyć listenera, root SSH wymaga ostrożności. Nie wystawiać bind 0.0.0.0 ani port forward na routerze.

Dowód: operator potwierdził działającą przeglądarkę, PF o 09:51:20–21 pass,in na vtnet1 i pass,out vtnet3 z CT211 → 10.77.40.10:3000, source ports 56990/56994/57006/57010/59452. Ścieżka przechodzi przez monitorowany interfejs; sam PF log SYN nie jest dowodem IDS alertu, ten uzyskano osobno.

## 15. Web Application Detection — trzeci SID

Końcowy własny plik /usr/local/etc/suricata/labb-custom/labb.rules:
```text
alert http 10.77.10.10 any -> 10.77.20.10 80 (msg:"LABB DETECT HTTP ids-test"; flow:established,to_server; http.uri; content:"/ids-test"; sid:9000210; rev:1;)

alert dns 10.77.10.10 any -> 10.77.20.20 53 (msg:"LABB DETECT DNS test domain"; flow:to_server; dns.query; content:"ids-test.lab.test"; nocase; startswith; endswith; sid:9000211; rev:1;)

alert http 10.77.10.10 any -> 10.77.40.10 3000 (msg:"LABB DETECT Juice Shop HTTP test header"; flow:established,to_server; http.user_agent; content:"LABB-WEB-TEST"; sid:9000212; rev:1;)
```

OPNsense — procedura zastosowana dla SID9000212 (alert potwierdza aktywność; osobny output backupu/walidacji tej edycji nie dostarczony):
```sh
(
set -e
RULES=/usr/local/etc/suricata/labb-custom/labb.rules
BACKUP="/root/labb-rules-before-web-$(date +%Y%m%d-%H%M%S).rules"
cp -p "$RULES" "$BACKUP"
if ! grep -q 'sid:9000212;' "$RULES"; then
    cat >> "$RULES" <<'EOF'

alert http 10.77.10.10 any -> 10.77.40.10 3000 (msg:"LABB DETECT Juice Shop HTTP test header"; flow:established,to_server; http.user_agent; content:"LABB-WEB-TEST"; sid:9000212; rev:1;)
EOF
fi
cat "$RULES"
if ! suricata -T -c /usr/local/etc/suricata/suricata.yaml --init-errors-fatal; then
    cp -p "$BACKUP" "$RULES"
    exit 1
fi
configctl ids restart
service suricata status
)
```

alert generuje zdarzenie zamiast drop; http i dns oznaczają rozpoznany protokół aplikacyjny, nie jedynie numer portu. Kierunek -> ze wskazanego klienta do konkretnego serwera. flow established/to_server ogranicza HTTP do ustanowionej sesji i żądania. http.uri i http.user_agent to bufory aplikacyjne; content to dopasowanie ciągu; sid identyfikator reguły, rev jej wersja. Obecna reguła UA dopasowuje podciąg, nie wyłącznie równy nagłówek. Nie jest detekcją SQLi/XSS ani exploitów; celowo benign marker, dowód inspekcji TCP3000. Severity 3 to wartość w EVE, nie CVSS.

PVE — rzeczywiście wykonane:
```bash
pct exec 211 -- python3 -c 'import urllib.request; print(urllib.request.urlopen("http://shop.lab.test:3000/", timeout=5).status)'
pct exec 211 -- python3 -c 'import urllib.request; r=urllib.request.Request("http://shop.lab.test:3000/", headers={"User-Agent":"LABB-WEB-TEST"}); print(urllib.request.urlopen(r, timeout=5).status)'
```
OPNsense:
```sh
grep '"signature_id":9000212' /var/log/suricata/eve.json | tail -n 5
```
Oba żądania HTTP 200. Marker dodatni zarejestrowany, w udostępnionym wycinku brak alertu dla normalnego UA. Pełny test negatywny wymaga odczytu od konkretnego offsetu lub okna czasu (plan, nie wykonany osobno). EVE log potwierdza parser HTTP na porcie 3000 i działanie IDS.

## 16. Macierz odbioru i materiał dowodowy (05.12 UTC)

Identyfikatory D05-* to dodatkowe lokalne ID raportu, nie zmieniają istniejących LABB-01–03. PASS oznacza tylko opisany przypadek i dowód.

| ID | Oczekiwane | Zaobserwowane | Status |
|---|---|---|---|
| LABB-01 | CLIENT→WWW HTTP80 allow | 08:49:24 PF pass + HTTP200 | PASS |
| LABB-02 | CLIENT→WWW SSH22 block | 08:49:25–27 PF block + timeout | PASS |
| LABB-03 | /ids-test alert | 08:51:09 SID9000210, allowed, HTTP200 | PASS IDS |
| D05-01 | DNS CLIENT przed allow UDP/TCP block | 08:34:39/42 PF block + timeout | PASS baseline |
| D05-02 | DNS CLIENT po allow UDP/TCP | 08:42:10/11 PF pass + dig NOERROR | PASS |
| D05-03 | DNS zewnętrzny brak upstream | 08:42:14 REFUSED i dnsmasq query log | PASS odmowy resolvera |
| D05-04 | CLIENT→DNS SSH block | 08:42:15–17 PF block + timeout | PASS |
| D05-05 | DNS marker UDP | 08:51:07.597571 EVE SID9000211 | PASS IDS |
| D05-06 | DNS marker TCP | 08:51:08.482268 EVE SID9000211 | PASS IDS |
| D05-07 | DMZ→DNS przed allow UDP/TCP block | 09:37:08 i 09:38:02–03 PF block | PASS baseline |
| D05-08 | DMZ→DNS po allow UDP | 09:39:42 PF pass + NOERROR | PASS |
| D05-09 | DMZ→DNS po allow TCP | 09:39:47 PF pass + NOERROR | PASS |
| D05-10 | DMZ→WWW TCP80 block | 09:42:48–49 PF block + timeout | PASS |
| D05-11 | DMZ→MGMT TCP443 block | 09:48:40–41 PF block + timeout | PASS |
| D05-12 | DMZ→CLIENT TCP22 block | 09:47:07–08 PF block + timeout | PASS |
| D05-13 | DMZ→Internet ICMP block | 09:47:12–13 PF block + 100% packet loss | PASS dla ICMP |
| D05-14 | CLIENT→APP3000 przed allow block | 09:41:54–56 PF block + timeout | PASS baseline |
| D05-15 | CLIENT→APP3000 po allow | 09:44:53 PF pass + HTTP200 | PASS |
| D05-16 | CLIENT→DMZ SSH22 block | 09:44:58–09:45:00 PF block + timeout | PASS |
| D05-17 | shop.lab.test rozwiązywane przez oba CT | dig 10.77.40.10 | PASS |
| D05-18 | systemowy resolver CT211 po reboot | getent 10.77.40.10 + HTTP200 | PASS |
| D05-19 | przeglądarka przez tunel | operator + PF 09:51:20–21 | PASS |
| D05-20 | Web marker na TCP3000 | 09:53:26.602969 EVE SID9000212, HTTP200 | PASS IDS |
| D05-21 | zwykły UA / zwykły DNS | poprawne odpowiedzi; brak dodatkowego odpowiadającego alertu w dostarczonym wycinku | częściowa kontrola negatywna; pełne okno do potwierdzenia |
| D05-22 | restart usługi po migracji | nowy PID90046 oraz oba SID; APP unit enabled | PASS restart IDS, nie cold boot całego rozszerzenia |

### Fragmenty logów PF (oryginalne pola CSV, skrócono nagłówki syslog)

```text
2026-12-05T08:34:39+00:00 ... vtnet1,match,block,in,4,...,17,udp,81,10.77.10.10,10.77.20.20,45638,53,61
2026-12-05T08:42:10+00:00 ... vtnet1,match,pass,in,4,...,17,udp,81,10.77.10.10,10.77.20.20,35642,53,61
2026-12-05T08:42:11+00:00 ... vtnet1,match,pass,in,4,...,6,tcp,60,10.77.10.10,10.77.20.20,45153,53,0,S,...
2026-12-05T08:42:15+00:00 ... vtnet1,match,block,in,4,...,6,tcp,60,10.77.10.10,10.77.20.20,53310,22,0,S,...
2026-12-05T08:49:24+00:00 ... vtnet1,match,pass,in,4,...,6,tcp,60,10.77.10.10,10.77.20.10,55560,80,0,S,...
2026-12-05T08:49:25+00:00 ... vtnet1,match,block,in,4,...,6,tcp,60,10.77.10.10,10.77.20.10,54548,22,0,S,...
2026-12-05T09:37:08+00:00 ... vtnet3,match,block,in,4,...,17,udp,81,10.77.40.10,10.77.20.20,49561,53,61
2026-12-05T09:39:42+00:00 ... vtnet3,match,pass,in,4,...,17,udp,81,10.77.40.10,10.77.20.20,44865,53,61
2026-12-05T09:39:47+00:00 ... vtnet3,match,pass,in,4,...,6,tcp,60,10.77.40.10,10.77.20.20,34783,53,0,S,...
2026-12-05T09:41:54+00:00 ... vtnet1,match,block,in,4,...,6,tcp,60,10.77.10.10,10.77.40.10,37862,3000,0,S,...
2026-12-05T09:42:48+00:00 ... vtnet3,match,block,in,4,...,6,tcp,60,10.77.40.10,10.77.20.10,36782,80,0,S,...
2026-12-05T09:44:53+00:00 ... vtnet1,match,pass,in,4,...,6,tcp,60,10.77.10.10,10.77.40.10,51026,3000,0,S,...
2026-12-05T09:44:58+00:00 ... vtnet1,match,block,in,4,...,6,tcp,60,10.77.10.10,10.77.40.10,39848,22,0,S,...
2026-12-05T09:47:07+00:00 ... vtnet3,match,block,in,4,...,6,tcp,60,10.77.40.10,10.77.10.10,50080,22,0,S,...
2026-12-05T09:47:12+00:00 ... vtnet3,match,block,in,4,...,1,icmp,84,10.77.40.10,1.1.1.1,datalength=64
2026-12-05T09:48:40+00:00 ... vtnet3,match,block,in,4,...,6,tcp,60,10.77.40.10,10.77.99.1,40126,443,0,S,...
2026-12-05T09:51:20+00:00 ... vtnet1,match,pass,in,4,...,6,tcp,60,10.77.10.10,10.77.40.10,56990,3000,0,S,...
2026-12-05T09:51:20+00:00 ... vtnet3,match,pass,out,4,...,6,tcp,60,10.77.10.10,10.77.40.10,56990,3000,0,S,...
```

PF zapisuje numer/UUID reguły, interface, reason, action, direction, IP version, protocol, źródło/cel i porty; S to SYN. Wpisy in/out dla jednego przepływu nie są dwoma osobnymi atakami. Retransmisje SYN po blokadzie mogą tworzyć wiele logów. Timeout bez logu nie dowodzi blokady.

### EVE JSON — wybrane pola z rzeczywistych rekordów, skrócone, nie pełny eksport

```json
{"timestamp":"2026-12-05T08:51:07.597571+0000","flow_id":877700719156047,"in_iface":"vtnet1","event_type":"alert","src_ip":"10.77.10.10","src_port":42273,"dest_ip":"10.77.20.20","dest_port":53,"proto":"UDP","alert":{"action":"allowed","signature_id":9000211,"rev":1,"signature":"LABB DETECT DNS test domain","severity":3},"dns":{"type":"request","queries":[{"rrname":"ids-test.lab.test","rrtype":"A"}]},"app_proto":"dns"}
{"timestamp":"2026-12-05T08:51:08.482268+0000","flow_id":1221401127234101,"in_iface":"vtnet1","event_type":"alert","src_ip":"10.77.10.10","src_port":35125,"dest_ip":"10.77.20.20","dest_port":53,"proto":"TCP","alert":{"action":"allowed","signature_id":9000211,"rev":1,"signature":"LABB DETECT DNS test domain","severity":3},"dns":{"type":"request","queries":[{"rrname":"ids-test.lab.test","rrtype":"A"}]},"app_proto":"dns"}
{"timestamp":"2026-12-05T08:51:09.363979+0000","flow_id":1558331789258704,"in_iface":"vtnet1","event_type":"alert","src_ip":"10.77.10.10","src_port":37802,"dest_ip":"10.77.20.10","dest_port":80,"proto":"TCP","alert":{"action":"allowed","signature_id":9000210,"rev":1,"signature":"LABB DETECT HTTP ids-test","severity":3},"http":{"hostname":"10.77.20.10","url":"/ids-test","http_method":"GET","status":200},"app_proto":"http"}
{"timestamp":"2026-12-05T09:53:26.602969+0000","flow_id":1738086857781884,"in_iface":"vtnet1","event_type":"alert","src_ip":"10.77.10.10","src_port":60786,"dest_ip":"10.77.40.10","dest_port":3000,"proto":"TCP","alert":{"action":"allowed","signature_id":9000212,"rev":1,"signature":"LABB DETECT Juice Shop HTTP test header","severity":3},"http":{"hostname":"shop.lab.test","http_port":3000,"url":"/","http_user_agent":"LABB-WEB-TEST","http_method":"GET","status":200},"app_proto":"http"}
```

### dnsmasq — wybrane rzeczywiste wpisy

```text
Dec  5 08:33:56 dnsmasq[636]: warning: no upstream servers configured
Dec  5 08:33:56 dnsmasq[636]: using only locally-known addresses for lab.test
Dec  5 08:42:11 dnsmasq[636]: query[A] www.lab.test from 10.77.10.10
Dec  5 08:42:11 dnsmasq[636]: config www.lab.test is 10.77.20.10
Dec  5 08:42:12 dnsmasq[661]: query[A] www.lab.test from 10.77.10.10
Dec  5 08:42:13 dnsmasq[636]: query[A] ids-test.lab.test from 10.77.10.10
Dec  5 08:42:14 dnsmasq[636]: query[A] google.com from 10.77.10.10
Dec  5 08:42:14 dnsmasq[636]: config error is REFUSED (EDE: not ready)
```

## 17. Troubleshooting i lessons learned

| Objaw | Rozpoznanie | Rozwiązanie / granica |
|---|---|---|
| pct not found / illegal pipefail | Wklejenie komend PVE do FreeBSD sh lub nieodpowiedniego shella | hostname, uname, command -v pct; oddzielne terminale |
| search/nameserver command not found | Wklejenie zawartości resolv.conf jako poleceń | To plik konfiguracyjny, nie skrypt |
| ping gateway timeout | PF block,in, ARP obecne | Nie otwierać ICMP bez potrzeby; log potwierdza politykę |
| apt offline Unable to fetch | Lokalna próba APT nie powiodła się | dpkg -i pięciu sprawdzonych pakietów, dpkg --audit |
| service masked/preset warning | Celowo zablokowany automatyczny start | Walidacja DNS, unmask, enable --now |
| DNS REFUSED | Brak upstream | Oczekiwana izolacja; odróżnić od timeout PF |
| latest.log pusty dla bieżącego dnia | Symlink na poprzedni dzień | Datowany plik, UTC; przyczyna symlinku pozostaje otwarta |
| suricata -T -S sukces, brak DNS alertu | Reguła nieobecna w aktywnej liście | dump-config, zmiana include, pełny -T, restart, świeży EVE |
| DNS po dig działa, aplikacja po nazwie nie | Stary resolv.conf po pct set | reboot CT211, getent, HTTP200 |
| curl not found w CT214 | Minimalny Debian | Python urllib w CT211; nie instalować niepotrzebnie |
| tar stdout write error | Podgląd archiwum przez head | Nie traktować jako dowodu uszkodzenia; sprawdzić checksum i ekstrakcję |
| Przeglądarka poza labem | PVE nie jest klientem w CLIENT | Loopback socat + pct exec nc + SSH local forwarding |
| Web3/AI warnings | Brak sieci/API/LLM | Udokumentować ograniczenie, nie osłabiać izolacji |
| Repeated timeouts i zawieszony paste | set -e / długi DNS / pomieszane prompty | Rozdzielać oczekiwane błędy, ograniczać timeouty, nie wklejać starych logów |

## 18. Ryzyka, rollback, dalsze kroki

- Manual rule-files override nadal może zastąpić listę managed feedów. Zabezpieczyć config.xml i własne pliki off-host, opracować wspieraną metodę custom feed, sprawdzić aktualizację na kopii. Nie uruchamiać updatera w ciemno. Trzy sygnatury są aktywne, nie dowodzi to pełnego pokrycia.
- Wcześniejszy cold boot VM210 03.12 dotyczył jednej reguły HTTP; po rozbudowie jeszcze nie potwierdzono cold boot całego zestawu ani aktualizacji, rebootu CT213/214, hosta, automatycznego startu CT (onboot0). Usługi enabled to nie retest.
- Przegląd ewentualnej szerszej/duplikowanej reguły HTTP; inwentaryzacja całego rulesetu PF, IPv6 i innych protokołów. Test ICMP nie dowodzi całkowitego braku egress. Same-zone L2 omija routing. DMZ nie ma fizycznego portu ani WAN w pokazanej architekturze, ale nie deklarujemy pełnego audytu izolacji.
- Rollback: zachować konsolę MGMT, kopię YAML i rules; po błędzie przywrócić właściwe kopie, zwalidować pełne -T, restart IDS i testy HTTP/DNS. W GUI wycofać wyłącznie dodane reguły po ocenie stanów PF. Przed rollback CT214 do starego SERVER najpierw zatrzymać Juice Shop i CT; nie przenosić działającej podatnej aplikacji do zaufanej strefy. Przywracanie pliku 214.conf tylko po inspekcji i w stanie stopped. Tunel kończy się Ctrl+C w obu terminalach.
- Brak potwierdzonej pełnej kopii off-host; snapshot 03.12 nie jest backupem. SMB 99.66% zajęte, thin-pool monitorowanie pojemności. Nie publikować prywatnych adresów zarządzania, kluczy, haseł, tokenów, pełnego XML i surowych sekretów. Repo nadal prywatne.
- Kolejny etap: CT215 Mini SOC w vmbr140/10.77.30.0/24. Plan Grafana Alloy (odbiór), Loki (przechowywanie), Grafana (dashboard), syslog TCP1514 jako propozycja; dokładny transport EVE JSON z FreeBSD nie został ustalony. Najpierw aktualna inwentaryzacja RAM/thin pool, bezpieczna komunikacja tylko wybranych źródeł i portów, retencja 3–7 dni jako plan, testy end-to-end i korelacja PF/EVE/DNS. Brak wdrożenia SOC.
- Później kontrolowane scenariusze rzeczywistych ataków na własny lab, alerty z testami negatywnymi i retestem po hardeningu, ewentualny IPS, automatyzacja Python, CI, kompletne dowody. Do tej pory 12/16 etapów roboczej roadmapy, nie 75% formalnego projektu/bezpieczeństwa. Nie włączano Kali dzisiaj.

## 19. Historia projektu i źródła

Wcześniejsze prace: Lab A konfiguracja enterprise HQ/Branch (VLAN/HSRP/OSPF/RSTP/LACP/DHCP/NAT/ACL/SSH/L2 hardening), baza zamknięta z wyjątkami; AAA niezaliczony i wycofany, rogue DHCP deferred, pełne HA i pozostałe wymagania otwarte. Lab B start 16.11 (VT-x/KVM), ACL i IDS MVP 22.11, 03.12 retest/cold boot i powiększenie LVM-thin +10 GiB i metadanych +256 MiB, 04.12 świeży alert. Raporty historyczne zachowują pełną chronologię i wcześniejsze komendy.

- [Lab A closure 07](https://github.com/r0lo16/secure-enterprise-network-lab/blob/main/docs/07-lab-a-baseline-closure-2026-11-15.md)
- [Lab B bootstrap 08](https://github.com/r0lo16/secure-enterprise-network-lab/blob/main/docs/08-lab-b-proxmox-bootstrap-2026-11-16.md)
- [Lab B ACL 09](https://github.com/r0lo16/secure-enterprise-network-lab/blob/main/docs/09-lab-b-firewall-acl-evidence-2026-11-22.md)
- [Lab B IDS MVP 10](https://github.com/r0lo16/secure-enterprise-network-lab/blob/main/docs/10-lab-b-ids-allow-block-detect-2026-11-22.md)
- [Lab B cold boot 11](https://github.com/r0lo16/secure-enterprise-network-lab/blob/main/docs/11-lab-b-cold-boot-persistence-lvm-resize-2026-12-03.md)

Ograniczenia dokumentacji: cytowane wycinki logów są skrócone (EVE wybrane pola, PF wielokropki). Nie załączono binarnych screenshotów, pełnych oryginalnych logów ani prywatnych konfiguracji. Nie wszystkie kliknięcia GUI i polecenia z wcześniejszych pominiętych wiadomości da się odtworzyć dosłownie; runbooki rekonstrukcyjne oznaczone jawnie. Wersje pakietów pochodzą z rzeczywistych wyników użytkownika. Nie wykonano nowych zmian infrastruktury podczas sporządzania raportu.
