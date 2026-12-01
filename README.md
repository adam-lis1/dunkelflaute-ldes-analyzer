[Work In Progress]

//Cel projektu:
1. Znalezienie w danych historycznych okresu dunkelflaute - niskiej produkcji z farm wiatrowych i słonecznych, wynikającej z warunków pogodowych
2. Na podstawie danych o zapotrzebowaniu i produkcji z tych dwóch źródeł, oszacowanie wymaganej pojemności baterii długoterminowej (przykładowo iron-air), potrzebnej do pokrycia deficytu energii.
3. Porównanie różnych, dostęnych na rynku tehcnologii magazynowania energii.

//Jak to osiagnać:
1. Pobranie historycznych danych z publicznego API Polskich Sieci Energetycznych (PSE, raport `his-wlk-cal`).
Dane jakie pobieram i ich rola:
`dtime_utc` - godzina i darta pomiaru w UTC, szukamy okresu dunkelflaute, UTC, aby uniknąć błedu przez zmianie czasu
`business_date` – data doby handlowej; służy do filtrowania zakresu dat przy pobieraniu danych z API.
`demand` – krajowe zapotrzebowanie na moc [MW]; pozwala określić, jaką część zapotrzebowania pokrywają źródła odnawialne.
 `wi` – generacja farm wiatrowych [MW].
 `pv` – generacja instalacji fotowoltaicznych [MW]; razem z `wi` tworzy łączną generację OZE analizowaną pod kątem niedoborów.
2. Zapisanie danych do pliku CSV.
3. Odczyt i obróbka danych:
    -Uśrednienie danych z 15min interwałów, do 1h. Cel - przedstawienie zapotrzebowania i produkcji w MWh
    -Obliczenie sumy energi wyprodukowanej z instalacji wiatroeych i pv `pv + vi`
4. Wykrycie zjawiska dunkelflaute: Wyznaczenie sum kroczących w oknie 24, 72 i 96 godzin, znalezienie okresu o najniższym pokryciu zapotrzebowania przez źródła wiatrowe i pv.
5. Dobór magazynu długoterminowego energii LDES (Long-Duration Energy Storage), przy rozwaźeniue 3 róznych technologii magazynowania energii, porównując aspekty jak: typowy czas pracy, sprawność cyklu, koszt pojemności, ograniczenia lokalizacyjne. Baterie:
    -Li-ion (LFP)
    -Wanadowa Przepływowa (VRFB)
    -Żelazowo-powietrzna (Iron-Air)
6. Wizualizacja danych. Wygenerowanie wykresu deficytu mocy oraz krzywej rozładowania magazynu w czasie trwania flauty.

//Architektura(szkic):
python
użyte biblioteki: requests; pandas; matplotlib; sys
rozdzielenie pobrania danych od analizy:
-`fetcher.py` pobiera surowe dane z API PSE i zapisuje je do lokalnego pliku `.csv`
-`analyzer.py` wczytuje gotowy plik z dysku i wykonuje na danych operacje
-`visualizer.py` wykonuje wykresy

//Decyzje techniczne i przyjęte założenia:
-zapisanie danych z API w pliku CSV lokalnie na dysku. Cel- ograniczenie zapytań do API, przyspieszenie działania programu(nie trzeba za każdym razem wysyłac query)
-Uśrednienie danych 15-minutowych do pełnych godzin zachowuje bilans energii [MWh] w wielodniowym oknie dunkelflaute. Zjawisko to trwa kilka dni, więć krótkotrwałe spadki w produkcji energii nie oznaczają od razu, że dunkerflaute zachodzi. Uśrednianie danych może nieznacznie spłaszczać pojedyncze, 15-minutowe szczyty zapotrzebowania na moc (peak_mw), co przy wstępnym doborze pojemności LDES jest uproszczeniem, lecz nie wpływa w znacznym stopniu na wynik.



