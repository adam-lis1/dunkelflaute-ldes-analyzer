# Analizator Dunkelflaute w KSE i dobór magazynu energii (LDES) [Work In Progress]

## Motywacja i kontekst
Transformacja polskiego systemu elektroenergetycznego (KSE) oznacza stopniowe wycofywanie sterowalnych elektrowni węglowych oraz szybki przyrost produkcji mocy ze źródeł zależnych od pogody — farm wiatrowych i instalacji fotowoltaicznych (PV). Zjawiskiem występującym szczególnie w okresie jesienno-zimowym jest *Dunkelflaute*, czyli kilkudniowe wyże baryczne, podczas których produkcja z wiatru i słońca spada do niskich poziomów. Standardowe magazyny litowo-jonowe (projektowane zwykle na 2–4 godziny pracy) rozładowują się już pierwszej doby takiego zjawiska, dlatego ten projekt bada rzeczywistą skalę niedoborów energii w KSE oraz potencjał magazynów długoterminowych (LDES).

## Cel projektu
1. Znalezienie w danych historycznych okresu *Dunkelflaute* – niskiej produkcji z farm wiatrowych i słonecznych wynikającej z warunków pogodowych.
2. Na podstawie danych o zapotrzebowaniu i produkcji z tych dwóch źródeł – oszacowanie wymaganej pojemności baterii długoterminowej (przykładowo *iron-air*), potrzebnej do pokrycia deficytu energii.
3. Porównanie różnych, dostępnych na rynku technologii magazynowania energii.

## Jak to osiągnąć
1. **Pobranie historycznych danych z publicznego API Polskich Sieci Elektroenergetycznych (PSE, raport `his-wlk-cal`):**
   * `dtime_utc` – godzina i data pomiaru w UTC; szukamy okresu *Dunkelflaute* w czasie uniwersalnym, aby uniknąć błędów przy zmianie czasu.
   * `business_date` – data doby handlowej; służy do filtrowania zakresu dat przy pobieraniu danych z API.
   * `demand` – krajowe zapotrzebowanie na moc [MW]; pozwala określić, jaką część zapotrzebowania pokrywają źródła odnawialne.
   * `wi` – generacja farm wiatrowych [MW].
   * `pv` – generacja instalacji fotowoltaicznych [MW]; razem z `wi` tworzy łączną generację OZE analizowaną pod kątem niedoborów.
2. **Zapisanie danych do pliku CSV.**
3. **Odczyt i obróbka danych:**
   * Uśrednienie danych z 15-minutowych interwałów do 1h (cel: przedstawienie zapotrzebowania i produkcji w MWh).
   * Obliczenie sumy energii wyprodukowanej z instalacji wiatrowych i PV: `wi + pv`.
4. **Wykrycie zjawiska *Dunkelflaute*:** Wyznaczenie sum kroczących w oknach 24, 72 i 96 godzin oraz znalezienie okresu o najniższym pokryciu zapotrzebowania przez źródła wiatrowe i PV.
5. **Dobór magazynu długoterminowego energii LDES (*Long-Duration Energy Storage*):** Rozważenie 3 różnych technologii magazynowania energii i porównanie aspektów takich jak typowy czas pracy, sprawność cyklu, koszt pojemności oraz ograniczenia lokalizacyjne:
   * Li-ion (LFP) *(krótkoterminowy magazyn energii – punkt odniesienia)*,
   * Wanadowa przepływowa (VRFB),
   * Żelazowo-powietrzna (*Iron-Air*).
6. **Wizualizacja danych:** Wygenerowanie wykresu deficytu mocy oraz krzywej rozładowania magazynu w czasie trwania flauty.

## Architektura (szkic)
* **Język i użyte biblioteki:** Python (`requests`, `pandas`, `matplotlib`, `sys`).
* **Rozdzielenie pobierania danych od analizy:**
  * `fetcher.py` – pobiera surowe dane z API PSE i zapisuje je do lokalnego pliku `.csv`.
  * `analyzer.py` – wczytuje gotowy plik z dysku i wykonuje na danych operacje.
  * `visualizer.py` – wykonuje wykresy.

## Decyzje techniczne i przyjęte założenia
* **Zapisanie danych z API w pliku CSV lokalnie na dysku:** Ogranicza liczbę zapytań do API i przyspiesza działanie programu (nie trzeba za każdym razem wysyłać zapytań sieciowych).
* **Uśrednienie danych 15-minutowych do pełnych godzin:** Zachowuje bilans energii [MWh] w wielodniowym oknie *Dunkelflaute*. Zjawisko to trwa kilka dni, więc krótkotrwałe spadki w produkcji energii nie oznaczają od razu, że *Dunkelflaute* zachodzi. Uśrednianie danych może nieznacznie spłaszczać pojedyncze, 15-minutowe szczyty zapotrzebowania na moc (`peak_mw`), co przy wstępnym doborze pojemności LDES jest uproszczeniem, lecz nie wpływa w znacznym stopniu na wynik.
* **Zastosowanie sumy kroczącej:** Pozwala przeskanować każdy możliwy ciągły przedział 24, 72 lub 96 godzin w całym roku, niezależnie od tego, o której godzinie zaczęło się i skończyło załamanie pogody.