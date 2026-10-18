# Procedury testów i odbioru

Aktualizacja 2026-10-18: bieżące wyniki i poziomy dowodów są w [raporcie](../../../docs/05-lab-a-hardening-status.md). Poniżej zachowano procedury przygotowane dla pakietu; nie są one samodzielnym potwierdzeniem wykonania wszystkich testów.

Przy każdym teście zapisz checkpoint, urządzenie źródłowe, aktualny IP, polecenie/URL, oczekiwany i rzeczywisty wynik, licznik przed/po, plik dowodu.
Hasła/hashe, klucze i osobiste ścieżki usuń z publikowanych materiałów.

| ID | Etap | Próba | Oczekiwany wynik |
| --- | --- | --- | --- |
| T15-01 | 15 | Nowa sesja SSH z HQ-PC-ADMIN do 7 adresów z START-TUTAJ | Wszystkie logowania dozwolone |
| T15-02 | 15 | SSH z HQ-PC-USERS do tych samych 7 adresów | Wszystkie odrzucone; wzrost deny VTY |
| T15-03 | 15 | BR-PC-01 → SSH do 10.20.60.2 | Odmowa przez VTY mimo wspólnego VLAN-u |
| T15-04 | 15 | Telnet z Admina do 7 adresów | Odmowa; transport input ssh na wszystkich VTY |
| T15-05 | 15 | show interfaces status i show interfaces trunk | Niepodłączone porty disabled/VLAN999, aktywne uplinki pozostają |
| T15-06 | 15 | Users/Guest/Branch → ping internet.lab.test | DNS i ICMP działają |
| T16-01 | 16 | Odnowienie DHCP Users, Guest, Branch | Adres właściwej sieci, brama, DNS; nie tylko zachowany stary adres |
| T16-02 | 16 | Tabela snooping na właściwym switchu dostępowym | Dynamiczne bindingi odpowiadają klientom po odnowieniu |
| T16-03 | 16 | show port-security interface na 5 portach hostów | MAC zgodne z weryfikacja-statyczna.json; brak niespodziewanych naruszeń |
| T16-04 | 16 | SSH i DNS/HTTPS po ochronie L2 | Admin nieodcięty; dozwolone usługi działają |
| T17-01 | 17 | Users/Branch → DNS i https://portal.corp.lab (po dodaniu rekordu) | Działa; jeśli rekord jeszcze nie dodany, https://portal.lab.test testuje ten sam serwer |
| T17-02 | 17 | Users/Branch → http://portal.lab.test i ping 10.10.30.10 | Blokada zamierzona; równocześnie DNS/HTTPS muszą działać |
| T17-03 | 17 | Users → Management, Branch → Management, Guest → portal i Branch | Blokady potwierdzone wzrostem właściwych deny ACL |
| T17-04 | 17 | Guest → internet.lab.test oraz ping 10.10.50.1 | Dozwolone; DNS wyjątkiem do HQ |
| T17-05 | 17 | Users/Guest/Branch → 10.255.0.6 SSH | Blokada; Admin → ten adres SSH działa |
| T17-06 | 17 | HSRP obu CORE i OSPF FULL | Jedno Active, jedno Standby per grupa; sąsiedztwa zachowane |
| T17-07 | 17 | CORE-01: priority 90 wyłącznie VLAN50; test Guest | CORE-02 przejmuje bramę, DNS/Internet działa, portal/Branch blokowane; zebrać liczniki na CORE-02 |
| T17-08 | 17 | Przywrócenie CORE-01 priority110 VLAN50 | Docelowe role odzyskane; ponowny krótki test Guest |
| T18-01 | 18 | show ntp associations/status/clock | Synchronizacja, nie tylko obecna konfiguracja serwera |
| T18-02 | 18 | Wygenerowany łagodny komunikat konfiguracji | Rekord Syslog na serwerze 10.10.30.10 z właściwego urządzenia |
| T18-03 | 18 | HTTPS portal.corp.lab z Users/Branch i Guest | Users/Branch działają, Guest blokowany |

## Kontrolowane testy przed/po pozostają do zaplanowania i wykonania

- Rogue DHCP: w osobnych kopiach baseline i hardeningu, na wskazanym testowym porcie. Po paczce 15 wolne porty są wyłączone; nie wpinaj nowego serwera i nie uznawaj ciszy za dowód DHCP Snooping. Port testowy trzeba świadomie uruchomić w odpowiednim VLAN-ie, pozostawić untrusted i po teście przywrócić BLACKHOLE/shutdown.
- Rogue switch/BPDU Guard: pojedynczy dodatkowy switch na dedykowanym porcie, bez tworzenia pętli i bez połączenia z fizyczną siecią. Dowód: BPDU i stan err-disabled, a nie sam brak pingu. Po teście odłącz urządzenie testowe przed odzyskaniem portu.
- Port Security: naruszenie przez inny MAC w kontrolowanej kopii i na porcie klienta, **nie administratora**. Dowód: licznik naruszeń i drops w trybie restrict. To symulacja naruszenia polityki MAC, nie automatycznie pełny MAC flooding.
- Zmiana root bridge: oddzielny test z kontrolowanym switchem, zachowanymi priorytetami i udokumentowanym przywróceniem. Nie obniżaj priorytetów istniejących CORE podczas nakładania paczek.
- Awaria bramy HSRP, uplinku dostępowego oraz całego CORE to różne próby. Dla całego CORE-01 udokumentuj spodziewaną utratę WAN z obecną topologią, nie wpisuj „pełna redundancja WAN”.

## AAA — nie wdrażaj w ciemno

Po udanej paczce 18 wykonamy pilotaż AAA lokalnego na jednym routerze przez lokalną konsolę, przy zachowanym koncie netadmin i nowej kopii `.pkt`.
Najpierw trzeba potwierdzić obsługę `aaa` oraz metod logowania w tej implementacji Packet Tracera. Nie zmieniamy jednocześnie kont, haseł, autoryzacji EXEC i linii konsoli.
Akceptacja wymaga nowej sesji SSH z dobrym hasłem, odrzucenia błędnego hasła, zachowanego poziomu uprawnień i działającego dostępu awaryjnego przez konsolę.
Brak RADIUS/TACACS+ oznacza brak centralnego AAA/accounting — nie opisujemy lokalnego hasła jako wdrożenia centralnego AAA.

## Po odbiorze

Zapisz dowody i aktualne konfiguracje po sanitacji; dopiero wtedy aktualizuj statusy GitHub/Notion.
Rozbieżności względem wymagań (Guest DNS w HQ, Branch Management we wspólnym VLAN, brak hosta i testów IoT; Voice pozostaje poza zakresem bazowym zgodnie z architekturą, zakres AAA) wymagają jawnej decyzji lub implementacji — nie ukrywamy ich pod etykietą „Lab A zakończony”.
