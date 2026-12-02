# Analizator Dunkelflaute w KSE i dobór magazynu energii (LDES) [Work In Progress]

## Motywacja i kontekst
Transformacja polskiego systemu elektroenergetycznego (KSE) oznacza stopniowe wycofywanie sterowalnych elektrowni węglowych oraz szybki przyrost produkcji mocy ze źródeł zależnych od pogody — farm wiatrowych i instalacji fotowoltaicznych (PV). Zjawiskiem występującym szczególnie w okresie jesienno-zimowym jest *Dunkelflaute*, czyli kilkudniowe wyże baryczne, podczas których produkcja z wiatru i słońca spada do niskich poziomów. Standardowe magazyny litowo-jonowe (projektowane zwykle na 2–4 godziny pracy) rozładowują się już pierwszej doby takiego zjawiska, dlatego ten projekt bada rzeczywistą skalę niedoborów energii w KSE oraz potencjał magazynów długoterminowych (LDES), porównując 3 różne rozwiazania magazynowania energii.

## Cel projektu
1. Znalezienie w danych historycznych okresu *Dunkelflaute* – niskiej produkcji z farm wiatrowych i słonecznych wynikającej z warunków pogodowych.
2. Na podstawie danych o zapotrzebowaniu i produkcji z tych dwóch źródeł – oszacowanie wymaganej pojemności baterii długoterminowej (przykładowo *iron-air*), potrzebnej do pokrycia deficytu energii.
3. Porównanie różnych, dostępnych na rynku, lub testowanych na wiekszej skali (TRL 7-9), technologii magazynowania energii.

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
   * Wanadowa przepływowa (VFB),
   * Żelazowo-powietrzna (*Iron-Air*).
6. **Wizualizacja danych:** Wygenerowanie wykresu deficytu mocy oraz krzywej rozładowania magazynu w czasie trwania flauty.

## Architektura (szkic)
* **Język i użyte biblioteki:** Python (`requests`, `pandas`, `matplotlib`, `sys`).
* **Rozdzielenie pobierania danych od analizy:**
  * `fetcher.py` – pobiera surowe dane z API PSE i zapisuje je do lokalnego pliku `.csv`.
  * `analyzer.py` – wczytuje gotowy plik z dysku i wykonuje na danych operacje, porównuje rozwiazania magazywnoania energii.
  * `visualizer.py` – wykonuje wykresy.

## Decyzje techniczne i przyjęte założenia
* **Zapisanie danych z API w pliku CSV lokalnie na dysku:** Ogranicza liczbę zapytań do API i przyspiesza działanie programu (nie trzeba za każdym razem wysyłać zapytań sieciowych).
* **Uśrednienie danych 15-minutowych do pełnych godzin:** Zachowuje bilans energii [MWh] w wielodniowym oknie *Dunkelflaute*. Zjawisko to trwa kilka dni, więc krótkotrwałe spadki w produkcji energii nie oznaczają od razu, że *Dunkelflaute* zachodzi. Uśrednianie danych może nieznacznie spłaszczać pojedyncze, 15-minutowe szczyty zapotrzebowania na moc (`peak_mw`), co przy wstępnym doborze pojemności LDES jest uproszczeniem, lecz nie wpływa w znacznym stopniu na wynik.
* **Zastosowanie sumy kroczącej:** Pozwala przeskanować każdy możliwy ciągły przedział 24, 72 lub 96 godzin w całym roku, niezależnie od tego, o której godzinie zaczęło się i skończyło załamanie pogody.

### Poziom odniesienia dla deficytu OZE w KSE
* **Wygładzanie generacji względem średniej rocznej (`target_share`):** W polskim systemie (KSE) wiatr i PV pokrywają średnio ok. 25–30% rocznego zapotrzebowania. Zadaniem modelowanego magazynu nie jest zasilenie 100% kraju wyłącznie z OZE i baterii, lecz wyrównanie generacji w oknach *Dunkelflaute* (24 h, 72 h, 96 h) do średniego rocznego udziału OZE w KSE (`target_share = sum(wi + pv) / sum(demand)`).

### Model kosztowy i parametry technologii magazynowania energii
Zamiast jednego uśrednionego kosztu pojemności niezależnego od czasu pracy, model wykorzystuje standardowy dwuczłonowy wzór nakładów inwestycyjnych:

$$\text{CAPEX}_{\text{total}} = c_P \cdot P_{\text{max}} + c_E \cdot E_{\text{nom}}$$

gdzie $c_P$ $[\text{USD/kW}]$ oznacza koszt podsystemu mocy (falowniki PCS, transformatory, rozdzielnice), $c_E$ $[\text{USD/kWh}]$ oznacza koszt podsystemu pojemności (ogniwa lub zbiorniki elektrolitu), $P_{\text{max}}$ to maksymalny godzinowy niedobór mocy (`peak_mw`), a $E_{\text{nom}}$ to wymagana pojemność użyteczna (`deficit_mwh`). Koszt jednostkowy przy czasie ciągłego rozładowania $d = E_{\text{nom}} / P_{\text{max}}$ wynosi $\text{CAPEX}_{\text{unit}}(d) = \frac{c_P}{d} + c_E$.

| Technologia | Poziom TRL | Sprawność RTE [%] (AC-AC) | Koszt mocy $c_P$ [USD/kW] | Koszt pojemności $c_E$ [USD/kWh] | Typowy czas pracy | Koszt całkowity przy 100 h | Założenia i źródło bazowe |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Li-ion (LFP)** | TRL 9 | **85%** *(83–88%)* | **260** *(200–320)* | **260** *(220–320)* | 4 h | **262,6 USD/kWh** *(325,0 przy 4 h)* | Punkt odniesienia SDES; koszt kompletnego systemu z BMS i chłodzeniem (*NLR ATB 2024b*, *PNNL-33283*). |
| **Wanadowa przepływowa (VRFB)** | TRL 8–9 | **70%** *(65–75%)* | **800** *(650–950)* | **305** *(250–380)* | 24 h | **313,0 USD/kWh** *(338,3 przy 24 h)* | Niezależne skalowanie mocy i pojemności, >15 000 cykli; uwzględnia straty pomp elektrolitu (*PNNL-33283*, *Applied Energy* 2020). |
| **Żelazowo-powietrzna (Iron-Air)** | TRL 7–8 *(FOAK)* | **45%** *(40–50%)* | **850** *(NOAK: 700–1000)* | **20** *(NOAK: 15–30)* | 100 h | **28,5 USD/kWh** *(wariant NOAK)* | Docelowy koszt produkcji wielkoskalowej (NOAK); niska sprawność wymaga większej nadwyżki OZE do ładowania (*U.S. DOE LDES Liftoff* 2023). |

## Ograniczenia modelu (Boundary Conditions)
1. **Porównanie początkowego CAPEX zamiast pełnego kosztu uśrednionego (LCOS):** Model zestawia nakłady inwestycyjne ($c_P$ i $c_E$), pomijając koszty eksploatacyjne (O&M), koszt kapitału (WACC), okresową wymianę ogniw (*augmentation* w LFP) oraz różnice w żywotności kalendarzowej (15 lat dla LFP wobec 20–25 lat dla VRFB i *Iron-Air*).
2. **Warunek początkowy pełnego naładowania ($SoC_0 = 100\%$):** Analiza zakłada pełne naładowanie magazynu przed wystąpieniem najgorszego okna *Dunkelflaute* i nie symuluje sekwencji kilku następujących po sobie wyżów barycznych, w których magazyn o niskim RTE (*Iron-Air*, $\eta = 45\%$, wymagający $2{,}22\text{ MWh}$ na ładowanie każdej $1\text{ MWh}$ deficytu) mógłby nie zdążyć się w pełni naładować.
3. **Izolacja podsystemu OZE + magazyn od reszty KSE:** Bilans celowo pomija elektrownie wodne szczytowo-pompowe (ESP), elektrociepłownie, bloki konwencjonalne, mechanizmy DSR oraz wymianę na połączeniach transgranicznych (ENTSO-E).
4. **Brak ograniczeń sieciowych i terenowych:** Deficyt liczony jest zagregowanie dla całego KSE, z pominięciem wąskich gardeł sieci 400/220 kV oraz zapotrzebowania na powierzchnię zabudowy (istotnego przy niskiej gęstości mocy instalacji VRFB i *Iron-Air*).
5. **Uśrednienie interwałów 15-minutowych do 1 godziny:** Agregacja pomiarów PSE `his-wlk-cal` z 15 min do 1 h zachowuje dokładny bilans energii [MWh] w oknach 24–96 h, ale nieznacznie spłaszcza chwilowe szczyty zapotrzebowania na moc (`peak_mw`).

## Bibliografia i źródła danych
1. **NLR (dawniej NREL) – *2024b Annual Technology Baseline (ATB): Utility-Scale Battery Storage*:** wartość bazowa sprawności AC-AC (85%), 15-letni okres eksploatacji oraz metodologia podziału kosztów BESS dla Li-ion LFP. URL: https://atb.nlr.gov/electricity/2024b/utility-scale_battery_storage
2. **PNNL / U.S. DOE – Viswanathan et al. (2022), *2022 Grid Energy Storage Technology Cost and Performance Assessment* (`PNNL-33283`):** dane bazowe do kalibracji kosztów mocy ($c_P$) i pojemności ($c_E$) dla systemów Li-ion LFP (324 USD/kWh przy 4 h) oraz VRFB (385 USD/kWh przy 10 h). URL: https://www.pnnl.gov/sites/default/files/media/file/ESGC%20Cost%20Performance%20Report%202022%20PNNL-33283.pdf
3. **U.S. Department of Energy (DOE) – *Pathways to Commercial Liftoff: Long Duration Energy Storage* (2023):** parametry techniczno-ekonomiczne technologii *Iron-Air* (docelowy koszt NOAK $c_E \le 20\text{ USD/kWh}$, sprawność AC-AC 40–50%, czas pracy 100 h, poziom TRL 7–8). URL: https://www.energy.gov/sites/default/files/2023-09/Pathways%20to%20Commercial%20Liftoff%20Long%20Duration%20Energy%20Storage%20Opportunities_508.pdf
4. **Polska Akademia Nauk (2026) – *Coal and Gas: the Two Pillars of Balancing the National Energy System*, *Archives of Mining Sciences*, 71(2), 293–302 (`DOI: 10.24425/ams.2026.158818`):** uzasadnienie wyboru 96-godzinnego okna *Dunkelflaute* jako scenariusza krytycznego dla KSE oraz analiza ograniczeń magazynów 4-godzinnych. URL: https://wydawnictwo.pan.pl/index.php/ams/article/download/2922/2346
5. **Kittel, M., Roth, A., & Schill, W.-P. (2026) – *Long-duration electricity storage needs for coping with Dunkelflaute events in Europe*, *Nature Communications*, 17(1), 4210 (`DOI: 10.1038/s41467-026-72681-5`):** uzasadnienie wpływu wymiany transgranicznej na redukcję krajowego zapotrzebowania na LDES w Europie. Preprint: https://arxiv.org/abs/2411.17683
6. **Guarnieri, M., Trovò, A., & Picano, F. (2020) – *Enhancing the efficiency of kW-class vanadium redox flow batteries by flow factor modulation*, *Applied Energy*, 262, 114532 (`DOI: 10.1016/j.apenergy.2020.114532`):** eksperymentalne uzasadnienie sprawności systemowej AC-AC dla VRFB na poziomie ~70% po uwzględnieniu strat pomp elektrolitu i falowników.
7. **Huang, Q. et al. (2024) – *Gaining Insight into Lithium-Ion Battery Degradation by a Calorimetric Approach*, *Journal of Power Sources*, 608, 234628 (`DOI: 10.1016/j.jpowsour.2024.234628`):** uzasadnienie żywotności cyklicznej i wymagań zarządzania termicznego dla ogniw Li-ion (LFP).
8. **Li, B. et al. (2021) – *A Brief Climatology of Dunkelflaute Events over and Surrounding the North and Baltic Sea Areas*, *Energies*, 14(20), 6508 (`DOI: 10.3390/en14206508`):** klimatologiczna definicja zjawiska *Dunkelflaute* w regionie Morza Bałtyckiego i Europy Środkowej, uzasadniająca analizę okien 24–96 h. URL: https://www.mdpi.com/1996-1073/14/20/6508



