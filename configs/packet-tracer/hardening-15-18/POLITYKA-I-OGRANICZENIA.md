# Polityka paczki 17 i ograniczenia

Aktualizacja 2026-10-18: bieżące wyniki i poziomy dowodów są w [raporcie](../../../docs/05-lab-a-hardening-status.md). Poniżej zachowano procedury przygotowane dla pakietu; nie są one samodzielnym potwierdzeniem wykonania wszystkich testów.

Źródło wymagań: [00 — Karta projektu i wymagania](https://app.notion.com/p/3f6be458f58381759029e15cce631681).
Wymagania: DNS i HTTPS dla HQ/Branch, brak ogólnego dostępu do Management i serwerów, domyślna blokada między strefami, odizolowany Guest/IoT, SSH z Management, centralne logi i czas.
Nie zmieniono specyfikacji ani stron Notion. Pakiet został następnie wprowadzony przez operatora; testy funkcjonalne zgłoszono jako zgodne. Nie oznacza to zakończenia odbioru bezpieczeństwa.

| Źródło | Dozwolony cel/usługa | Blokowane |
| --- | --- | --- |
| Admin 10.10.10.10 | Zarządzanie i diagnostyka sieci | Nadal obowiązują uwierzytelnianie i SSH-only |
| HQ Users | DNS TCP/UDP 53 do 10.10.30.10; HTTPS 443 do portalu; Internet TCP 80/443 i ICMP do 198.51.100.10; własna brama ICMP | Pozostałe prywatne/transitowe sieci i usługi wewnętrzne |
| Branch Users | Jak HQ Users | Jak HQ Users; VTY blokuje też zarządzanie switchem w tym samym VLAN 60 |
| Guest | DHCP; wewnętrzny DNS jako świadomy wyjątek; własna brama ICMP; Internet jak wyżej | Portal, pozostałe HQ/Branch/transit/ISP-link |
| IoT | DNS i NTP do serwera; odpowiedzi diagnostyczne Admina | Nowe połączenia do Users/Management i pozostały ruch |
| Server 10.10.30.10 | Odpowiedzi DNS, HTTPS dla HQ/Branch/Admin, NTP dla urządzeń, odpowiedzi Adminowi | Nowe dowolne połączenia do użytkowników |
| Urządzenia Management | Syslog i NTP do serwera, DNS; odpowiedzi Adminowi | Dowolny ruch nie-Admina nieobjęty wyjątkami |

Wewnętrzny DNS dla Guest był już skonfigurowany i potwierdzony w rozmowie. To **wyjątek** od dosłownego „Guest wyłącznie Internet”, nie dowód absolutnego braku dostępu do HQ. Utrzymujemy go jawnie, zamiast usuwać działające DNS bez uprzedzenia.

Wirtualny ISP dostarcza loopback ICMP `198.51.100.10`, nie przeglądarkę ani serwer HTTP. Zezwolenia zewnętrznego TCP 80/443 są elementem polityki, a nie dowodem działającego WWW w symulowanym Internecie.

## Istotne ograniczenia

1. ACL IOS są stateless. `established` sprawdza flagi ACK/RST, nie przechowuje stanu sesji jak firewall. Reguły odpowiedzi DNS i NTP też nie dowodzą wcześniejszego żądania. Nie opisuj tego jako ochrony stanowej.
2. Administrator ma uprzywilejowany dostęp na podstawie IP. Ta paczka nie implementuje 802.1X, DHCP Snooping + IP Source Guard ani DAI i nie gwarantuje ochrony przed podszyciem się pod IP/MAC Admina.
3. Ruch w tym samym VLAN omija ACL na routerze/SVI. W Branch zarządzanie switchem dzieli VLAN 60 z użytkownikami; ograniczenie VTY jest konieczne, ale nie zastępuje osobnego VLAN-u Management.
4. Reguły HSRP dotyczą istniejącego v1. Migracja na v2 wymagałaby także dopuszczenia 224.0.0.102 i osobnego testu; nie zmieniamy wersji protokołu.
5. IPv6 nie jest objęty tą polityką. Zapisane hosty mają IPv6 wyłączone, ale samo istnienie link-local nie dowodzi drożności/izolacji całej sieci IPv6.
6. IoT ma SVI i ACL, ale nie ma hosta testowego ani DHCP — konfiguracja nie stanowi pozytywnej/negatywnej walidacji tej strefy.
7. Port Security ogranicza źródłowe MAC na porcie. Nie jest pełnym testem MAC flooding i nie zastępuje pomiaru/dowodów scenariusza ataku.
8. HSRP zapewnia przejęcie bramy. Obecnie CORE-02 nie ma niezależnego uplinku do routera HQ. Utrata całego CORE-01 odcina HQ od WAN, mimo przejęcia bram.
9. Centralny DHCP to pojedynczy router HQ. Dwa relaye na CORE nie tworzą HA serwera DHCP.
10. Nazwa Server-PT `PVE.HYDRA.01` nie oznacza połączenia z rzeczywistym Proxmoxem. Lab A i Lab B pozostają technicznie odseparowane.

## Weryfikacja statyczna

Weryfikacja topologii wyklucza wszystkie podłączone porty z list wyłączenia. Weryfikacja MAC korzysta z fizycznych interfejsów rzeczywistych pięciu hostów w źródle.
95 testów małego modelu ACL obejmuje m.in. DHCP bootstrap/renew, DNS UDP/TCP, HTTPS i odmowy, odpowiedzi serwera/Admina, HSRP obu CORE oraz NTP/Syslog.
To NIE test parsera Cisco IOS, Packet Tracera, konwergencji, odnowienia DHCP, odpowiedzi aplikacji ani awarii. Wszystkie te wyniki pozostają do uzyskania w runtime.

## Dokumentacja techniczna wykorzystana przy przygotowaniu

- [Cisco: DHCP Snooping na Catalyst 2960](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960/software/release/12-2_58_se/configuration/guide/2960scg/swdhcp82.html) — porty trusted/untrusted, włączenie per VLAN i Option 82.
- [Cisco: DHCP Features, IOS 12.2](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst2960/software/release/12-2_44_se/configuration/guide/scg1/swdhcp82.pdf) — wyłączenie wstawiania Option 82.
- [Cisco: przykłady ACL](https://www.cisco.com/c/en/us/support/docs/ip/access-lists/26448-ACLsamples.html) — kierunek filtrowania i znaczenie established.
- [Cisco: HSRP](https://www.cisco.com/en/US/docs/ios-xml/ios/ipapp_fhrp/configuration/15-0s/fhp-hsrp.html) — adresy multicast v1/v2.
- [Cisco: centralized logging/time example](https://www.cisco.com/c/dam/en/us/solutions/collateral/enterprise/design-zone-security/safe-design-guide-edge-remote-access-vpn-ddos.pdf) — Syslog i NTP jako oddzielne kontrole.

Dokumentacja sprzętowego IOS nie gwarantuje implementacji każdej komendy w Packet Tracerze 9.0.1. Odmowę parsera należy zanotować, nie ignorować.
