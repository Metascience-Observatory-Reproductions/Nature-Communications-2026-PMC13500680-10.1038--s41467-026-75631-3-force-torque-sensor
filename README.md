# Reproducing data in "Monolithic 6-Axis Force/Torque Sensing by a Single Ultrathin Piezoceramic Shell" with a random number generator

## Summary

- All 119,246 values in the "Error(%FS)" column of the Source Data sheet for Supplementary Figs. S25 and S26 equal a short NumPy program seeded with 42. In each of the 240 frequency × axis groups, a uniform magnitude on [0.5, 1.5) is given a random sign from `choice([-1, 1])` and scaled so that the group's mean absolute error equals the value plotted in Fig. 4e.
- In the Source Data sheet for Fig. 5c, column "Fx (N)" (a 1 kHz trace), 6,998 of 8,477 cells in 40 stretches equal an offset plus 0.00096–0.00097 × the seed-42 NumPy normal draw for the same row. The other 1,479 are within 0.0001 N, one unit of the last printed digit. All six columns of the sheet follow the same stream, one 44,001-draw stretch per column in column order (row-to-row correlation 0.36–0.98).
- The paper presents the errors as results of "120,000 random loading trials" measured against a commercial reference sensor. It presents the Fig. 5c trace as "monitored force/torque variations" during a robot task. No passage says that either was simulated.
- The file's errors also give Fig. 4e and Supplementary Figs. S27 and S28, and 32 of the 40 Fig. 4d accuracies. The plotted Fx path of Fig. 5c is the file's Fx column vertex for vertex.

## Paper

Shoulu Gong, Xingyu Wei, Qi Zhou, Tianxiang Zheng, Guoran Zhang, Zheng Dou, Shuke Zang, Zihan Zhao, Yiyuan Yang, Zhiran Yi, Wenming Zhang, Lei Shao. "Monolithic 6-Axis Force/Torque Sensing by a Single Ultrathin Piezoceramic Shell". *Nature Communications* 17, 8880 (2026). DOI: [10.1038/s41467-026-75631-3](https://doi.org/10.1038/s41467-026-75631-3). Europe PMC: [PMC13500680](https://europepmc.org/article/PMC/PMC13500680).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** On the article page ([doi.org/10.1038/s41467-026-75631-3](https://doi.org/10.1038/s41467-026-75631-3)), open "Source data" and download `41467_2026_75631_MOESM8_ESM.xlsx`. The same file is in the PMC Open Access copy: [pmc.ncbi.nlm.nih.gov/articles/PMC13500680](https://pmc.ncbi.nlm.nih.gov/articles/PMC13500680/).
   - Sheet `Fig. S25 and Fig. S26`, column D `Error(%FS)`, cells D2:D119247 (identified by columns A–C, `f (Hz)`, `Axis`, `Count`).
   - Sheet `Fig. 5c`, column B `Fx (N)`, the 40 stretches between B265 and B15974 listed in `generate.py`.

   `figS25_S26_error.csv` and `fig5c_source_data.csv` in this repository are transcriptions of those sheets (`sheet_row` is the spreadsheet row; `transcribe.py` made them).
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13500680-10.1038--s41467-026-75631-3-force-torque-sensor.git
   cd Nature-Communications-2026-PMC13500680-10.1038--s41467-026-75631-3-force-torque-sensor
   ```
3. **Install.** Python 3, then `pip install -r requirements.txt`. The replay uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig. S25/S26 "Error(%FS)": 119,246 of 119,246 cells reproduced (240 groups, 40 frequencies x 6 axes)
   Fig. 5c "Fx (N)", 40 stretches: 6,998 of 8,477 cells reproduced; 1,479 more within one unit of the last digit; 0 further off
   126,244 of 126,244 cells reported as reproduced equal the published value; 1,479 Fig. 5c cells within 0.0001 N are not counted.
   ```
   Success is the last line saying every cell reported as reproduced equals the published value, and exit status 0. The script writes `compare.csv` with published, generated and diff for all 127,723 cells.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   rs = np.random.RandomState(42)
   rs.randint(0, 2**16, size=2007)        # 2,007 words used before the first group
   m = 0.5 + rs.random_sample(498)        # 1 Hz, Fx: 498 trials
   s = rs.choice([-1, 1], size=498)
   e = 0.699 * s * m / m.mean()           # 0.699 = Fig. 4e, 1 Hz, Fx
   print(np.round(e[:5], 4))
   z = np.random.RandomState(42).standard_normal(44001)
   print(np.round(-1.6e-05 + 0.00097 * z[6959:6964], 4))
   ```
   It prints:
   ```
   [ 0.7911 -0.8746 -0.8503  0.7899 -1.0284]
   [ 0.0001  0.0011  0.0002  0.0005 -0.0003]
   ```
   The first line equals cells D2:D6 of sheet `Fig. S25 and Fig. S26` (1 Hz, Fx, counts 1–5: 0.7911, -0.8746, -0.8503, 0.7899, -1.0284). The second equals cells B6961:B6965 of sheet `Fig. 5c` (0.0001, 0.0011, 0.0002, 0.0005, -0.0003). The 2,007 skipped words and the targets 0.699 (Fig. 4e) and -1.6e-05 + 0.00097 z come from `generate.py`.

## Dataset

The Source Data workbook has one sheet per figure panel. Two sheets hold the reproduced values:

- **`Fig. S25 and Fig. S26`** (columns `f (Hz)`, `Axis`, `Count`, `Error(%FS)`; 119,246 rows): one signed error per test, for 40 frequencies × 6 axes. Main text, Results: "Across a comprehensive evaluation comprising 120,000 random loading trials within the tested bandwidth" (protocol in Supplementary Table 7), "the sensor achieved decoupling accuracies of 99.377% and 99.373% for force and torque loads, respectively". Methods: "the decoupled outputs of the sensor were systematically compared against the ground truth of the commercial reference to calculate the load identification accuracy and the full-scale error percentage (%FS)." Supplementary Fig. S25 caption (Supplementary Information PDF): "Measured absolute magnitude errors of the F/T sensors for different for different frequency force loads (from 1 Hz to 40 Hz)". Fig. 4 caption: "e Variation of the average amplitude error for each axis during 1–40 Hz dynamic tests."
- **`Fig. 5c`** (columns `t (s)`, `Fx (N)`, `Fy (N)`, `Fz (N)`, `Mx (mN·m)`, `My (mN·m)`, `Mz (mN·m)`; 44,001 rows, 0–44 s at 1 kHz). Fig. 5 caption: "Experimental snapshots and monitored force/torque variations during a center of gravity (COG) estimation task on a transparent glass tube." Supplementary Fig. S42 caption: "Comparison of the raw and filtered signals in the COG estimation task."

Data availability: "Source data are provided in this paper." Code availability: "Data analysis made use of inbuilt functions in MATLAB and OriginLab." The paper's "simulated" refers to COMSOL models and a "simulated battery pack assembly" robot task (Fig. 5d), not to these sheets.

## Finding

```python
# Source Data of Gong et al. 2026 (Nat Commun 17:8880) regenerated with NumPy's legacy RandomState(42).
import csv
import numpy as np
AXES = ["Fx", "Fy", "Fz", "Mx", "My", "Mz"]

# Part 1. Sheet "Fig. S25 and Fig. S26", column "Error(%FS)": per frequency (1-40 Hz), for Fx, Fy, Fz, Mx,
# My, Mz: (target mean |error| = the Fig. 4e value, rows in the sheet, 32-bit words drawn before the group)
GROUPS = {
    1: [(np.float64(0.699), 498, 2007), (np.float64(0.677), 497, 1941), (np.float64(0.632), 499, 1982), (np.float64(0.832), 496, 1970), (np.float64(0.839), 497, 1915), (np.float64(0.498), 499, 1907)],
    2: [(np.float64(0.837), 497, 1970), (np.float64(0.667), 498, 1942), (np.float64(0.523), 499, 1997), (np.float64(0.765), 498, 1952), (np.float64(0.627), 496, 1929), (np.float64(0.556), 499, 1988)],
    3: [(np.float64(0.85), 496, 1999), (np.float64(0.821), 497, 1901), (np.float64(0.483), 499, 1952), (np.float64(0.78), 497, 1913), (np.float64(0.751), 498, 1985), (np.float64(0.618), 499, 1903)],
    4: [(np.float64(0.812), 498, 1980), (np.float64(0.666), 496, 1900), (np.float64(0.48), 499, 1936), (np.float64(0.602), 496, 1920), (np.float64(0.899), 497, 1912), (np.float64(0.532), 498, 2002)],
    5: [(np.float64(0.882), 497, 1985), (np.float64(0.611), 498, 2072), (np.float64(0.461), 499, 1965), (np.float64(0.816), 499, 1979), (np.float64(0.702), 498, 1907), (np.float64(0.436), 499, 2057)],
    6: [(np.float64(0.789), 499, 1977), (np.float64(0.779), 497, 1901), (np.float64(0.648), 498, 1947), (np.float64(0.74), 497, 1872), (np.float64(0.743), 496, 1969), (np.float64(0.612), 499, 1908)],
    7: [(np.float64(0.807), 497, 1947), (np.float64(0.631), 496, 1956), (np.float64(0.622), 499, 2040), (np.float64(0.631), 498, 1984), (np.float64(0.877), 497, 1916), (np.float64(0.544), 499, 2014)],
    8: [(np.float64(0.904), 496, 1952), (np.float64(0.813), 498, 1891), (np.float64(0.6), 499, 1996), (np.float64(0.655), 497, 1907), (np.float64(0.666), 498, 1952), (np.float64(0.506), 499, 1974)],
    9: [(np.float64(0.908), 498, 1968), (np.float64(0.895), 497, 1955), (np.float64(0.535), 499, 1922), (np.float64(0.856), 496, 1957), (np.float64(0.883), 497, 1960), (np.float64(0.507), 499, 1969)],
    10: [(np.float64(0.682), 497, 1872), (np.float64(0.689), 499, 1953), (np.float64(0.444), 498, 1923), (np.float64(0.766), 498, 1906), (np.float64(0.727), 499, 1955), (np.float64(0.572), 498, 2023)],
    11: [(np.float64(0.818), 499, 1909), (np.float64(0.845), 497, 1927), (np.float64(0.649), 499, 1946), (np.float64(0.869), 497, 1950), (np.float64(0.643), 496, 1961), (np.float64(0.505), 499, 1965)],
    12: [(np.float64(0.674), 497, 1966), (np.float64(0.735), 496, 1927), (np.float64(0.482), 499, 1914), (np.float64(0.796), 498, 1980), (np.float64(0.734), 497, 1921), (np.float64(0.575), 499, 2064)],
    13: [(np.float64(0.712), 498, 1900), (np.float64(0.88), 498, 1938), (np.float64(0.598), 499, 1951), (np.float64(0.891), 496, 1982), (np.float64(0.932), 498, 2025), (np.float64(0.592), 498, 2008)],
    14: [(np.float64(0.883), 497, 1976), (np.float64(0.731), 497, 1912), (np.float64(0.635), 498, 1945), (np.float64(0.728), 499, 1969), (np.float64(0.664), 497, 1980), (np.float64(0.462), 499, 1980)],
    15: [(np.float64(0.822), 496, 1948), (np.float64(0.873), 498, 1925), (np.float64(0.458), 499, 2010), (np.float64(0.673), 497, 1951), (np.float64(0.857), 496, 1972), (np.float64(0.522), 499, 1910)],
    16: [(np.float64(1.129), 496, 1856), (np.float64(1.014), 495, 1949), (np.float64(0.858), 498, 1984), (np.float64(1.016), 497, 1893), (np.float64(1.215), 496, 1964), (np.float64(0.772), 499, 2000)],
    17: [(np.float64(1.127), 495, 1864), (np.float64(1.029), 497, 1924), (np.float64(0.971), 498, 2001), (np.float64(1.42), 495, 1867), (np.float64(1.165), 495, 2024), (np.float64(0.974), 497, 1987)],
    18: [(np.float64(1.322), 497, 2003), (np.float64(1.13), 496, 1907), (np.float64(0.935), 498, 1897), (np.float64(1.325), 496, 1962), (np.float64(1.136), 497, 2002), (np.float64(0.96), 498, 1861)],
    19: [(np.float64(1.149), 496, 1945), (np.float64(1.22), 495, 1967), (np.float64(0.992), 498, 1936), (np.float64(1.191), 497, 1882), (np.float64(1.314), 496, 1904), (np.float64(0.976), 498, 1997)],
    20: [(np.float64(1.275), 495, 1974), (np.float64(1.332), 497, 1914), (np.float64(0.939), 497, 1896), (np.float64(1.404), 495, 2021), (np.float64(1.18), 495, 1931), (np.float64(0.975), 497, 1933)],
    21: [(np.float64(1.121), 497, 1949), (np.float64(1.256), 496, 1937), (np.float64(1.009), 498, 1993), (np.float64(1.296), 496, 1928), (np.float64(1.42), 497, 1939), (np.float64(1.15), 499, 1974)],
    22: [(np.float64(1.211), 496, 1988), (np.float64(1.48), 495, 1955), (np.float64(0.998), 498, 1934), (np.float64(1.325), 497, 2047), (np.float64(1.338), 496, 1951), (np.float64(1.034), 498, 1965)],
    23: [(np.float64(1.45), 495, 1954), (np.float64(1.511), 497, 1932), (np.float64(1.11), 498, 1979), (np.float64(1.44), 495, 2030), (np.float64(1.327), 495, 1963), (np.float64(1.138), 497, 1953)],
    24: [(np.float64(1.388), 497, 1976), (np.float64(1.415), 496, 1957), (np.float64(1.009), 497, 2033), (np.float64(1.518), 496, 1929), (np.float64(1.394), 497, 1966), (np.float64(0.99), 498, 1953)],
    25: [(np.float64(1.404), 496, 1920), (np.float64(1.436), 495, 2021), (np.float64(1.066), 498, 1972), (np.float64(1.477), 497, 1940), (np.float64(1.393), 496, 1955), (np.float64(1.037), 498, 1985)],
    26: [(np.float64(1.587), 495, 1915), (np.float64(1.621), 497, 1892), (np.float64(1.121), 498, 1936), (np.float64(1.69), 495, 1962), (np.float64(1.65), 495, 1945), (np.float64(1.075), 497, 2002)],
    27: [(np.float64(1.559), 497, 1961), (np.float64(1.56), 496, 1937), (np.float64(1.083), 498, 1990), (np.float64(1.56), 496, 1916), (np.float64(1.539), 497, 1926), (np.float64(1.223), 499, 1964)],
    28: [(np.float64(1.616), 496, 1976), (np.float64(1.526), 495, 2081), (np.float64(1.265), 497, 1943), (np.float64(1.469), 497, 1949), (np.float64(1.52), 496, 2037), (np.float64(1.264), 498, 1986)],
    29: [(np.float64(1.585), 495, 2029), (np.float64(1.701), 497, 1969), (np.float64(1.275), 498, 1967), (np.float64(1.523), 495, 1848), (np.float64(1.539), 495, 1933), (np.float64(1.14), 497, 1975)],
    30: [(np.float64(1.786), 497, 1941), (np.float64(1.884), 496, 2059), (np.float64(1.343), 498, 1965), (np.float64(1.58), 496, 2074), (np.float64(1.888), 497, 1908), (np.float64(1.218), 498, 1993)],
    31: [(np.float64(2.015), 495, 1987), (np.float64(1.77), 494, 1944), (np.float64(1.402), 498, 2030), (np.float64(1.831), 496, 1898), (np.float64(1.712), 495, 1896), (np.float64(1.49), 498, 1974)],
    32: [(np.float64(1.792), 494, 1961), (np.float64(2.023), 496, 1939), (np.float64(1.364), 497, 1991), (np.float64(1.871), 494, 1934), (np.float64(1.721), 494, 1976), (np.float64(1.461), 497, 1964)],
    33: [(np.float64(1.788), 496, 1862), (np.float64(1.955), 495, 1955), (np.float64(1.513), 498, 1943), (np.float64(1.812), 495, 1875), (np.float64(1.809), 496, 1978), (np.float64(1.462), 498, 1938)],
    34: [(np.float64(1.793), 495, 1902), (np.float64(1.983), 494, 1988), (np.float64(1.39), 497, 1948), (np.float64(1.967), 496, 1955), (np.float64(1.945), 495, 1900), (np.float64(1.43), 498, 1915)],
    35: [(np.float64(2.035), 494, 1917), (np.float64(1.841), 496, 1927), (np.float64(1.375), 498, 1979), (np.float64(1.964), 494, 1912), (np.float64(2.024), 494, 1939), (np.float64(1.473), 497, 1931)],
    36: [(np.float64(2.087), 496, 1935), (np.float64(2.105), 495, 1889), (np.float64(1.442), 497, 1956), (np.float64(1.887), 495, 1911), (np.float64(1.972), 496, 1865), (np.float64(1.639), 498, 1999)],
    37: [(np.float64(2.21), 495, 1928), (np.float64(2.092), 494, 1928), (np.float64(1.66), 498, 1917), (np.float64(2.151), 496, 1927), (np.float64(2.038), 495, 1942), (np.float64(1.566), 498, 1957)],
    38: [(np.float64(2.244), 494, 2059), (np.float64(2.194), 496, 2033), (np.float64(1.704), 497, 2012), (np.float64(2.153), 494, 1906), (np.float64(2.242), 494, 1869), (np.float64(1.655), 497, 2002)],
    39: [(np.float64(2.201), 496, 1896), (np.float64(2.11), 495, 2009), (np.float64(1.795), 498, 1971), (np.float64(2.21), 495, 1944), (np.float64(2.181), 496, 1941), (np.float64(1.772), 498, 1943)],
    40: [(np.float64(2.469), 495, 1951), (np.float64(2.353), 494, 1943), (np.float64(1.663), 497, 1943), (np.float64(2.307), 496, 1939), (np.float64(2.164), 495, 1950), (np.float64(1.705), 498, 1933)],
}

rs = np.random.RandomState(42)
errors = []   # (f, axis, count, error) in sheet order
for f in range(1, 41):
    for k in range(6):
        target, n, words_before = GROUPS[f][k]
        rs.randint(0, 2**16, size=words_before)   # draws not identified: skip them, one 32-bit word each
        magnitude = 0.5 + rs.random_sample(n)     # uniform on [0.5, 1.5)
        sign = rs.choice([-1, 1], size=n)          # random sign per trial
        error = target * sign * magnitude / np.mean(magnitude)
        for count in range(1, n + 1):
            errors.append((f, AXES[k], count, float(error[count - 1])))

# Part 2. Sheet "Fig. 5c", column "Fx (N)", 1 kHz: draw i of one seed-42 normal stream sits in sheet row
# i + 2; the screen fitted an offset a and scale b on 40 stretches of the trace: (first draw, rows, a, b)
FX_BLOCKS = [
    (263, 215, 1.6039730581308182e-05, 0.0009677538970610871), (479, 167, 4.730513163161218e-05, 0.0009661799194768296),
    (745, 316, -9.572267383581027e-05, 0.0009652409003841789), (1102, 253, -6.279280738522331e-05, 0.0009656052603766014),
    (1356, 183, -7.886216221247469e-05, 0.0009683852709394393), (1616, 134, -6.152800746014456e-05, 0.0009611787656529978),
    (1751, 183, -7.016232074196005e-06, 0.0009658393496408367), (2036, 269, 2.7774326542671893e-06, 0.0009681595431148317),
    (2306, 200, -2.681997146891648e-05, 0.0009663706962992863), (2557, 244, -3.0962107999598684e-05, 0.0009660351714601507),
    (3018, 134, 6.577924941348692e-05, 0.0009656278422862875), (3242, 212, -4.0664284449882176e-05, 0.0009675205181260284),
    (3482, 234, -9.830373087229909e-06, 0.0009659856372429437), (3717, 265, 7.432920213064259e-05, 0.0009663416774019352),
    (4048, 150, 7.34143972084485e-05, 0.0009670267992203004), (4208, 409, 5.9267250241634015e-05, 0.0009683304640442726),
    (4871, 126, -1.6267547591889183e-05, 0.0009639309083084564), (4998, 159, -3.396147853624839e-05, 0.0009676654267265543),
    (5377, 210, 5.1296935815076484e-05, 0.0009556818598912838), (5908, 150, 4.591951966694903e-06, 0.0009667209521616673),
    (6351, 167, 7.005207019123772e-05, 0.000968315352041277), (6519, 144, 5.74e-05, 0.0009691),
    (6739, 152, 5.067897749959921e-05, 0.0009719197976394478), (6959, 137, -1.6e-05, 0.00097),
    (7875, 149, -4.8985372298047865e-05, 0.000965380967024607), (8312, 414, -5.135228591234994e-05, 0.0009688143494351465),
    (8727, 531, -4.148070711055468e-06, 0.0009695880278558044), (9259, 314, 1.3662782368618937e-05, 0.0009662953064019865),
    (10218, 215, 0.01096078582064485, 0.000962984103007661), (12099, 146, 0.0059445833505290605, 0.0009686551100125307),
    (12246, 177, 0.005983265755895697, 0.0009736188519650679), (13226, 210, -4.633213371405129e-05, 0.0009730819792143355),
    (13583, 216, -5.665119038603707e-05, 0.0009715433204780614), (14121, 203, -3.851710301023936e-05, 0.000970070922652522),
    (14328, 253, -1.0368876076005104e-05, 0.0009726979510570464), (14716, 196, -4.5752990731782175e-05, 0.000968883752009837),
    (14984, 178, -1.2292142449287736e-05, 0.0009665673566823927), (15323, 164, 1.579490060191472e-05, 0.000952093306609395),
    (15561, 169, 4.090258693654895e-05, 0.0009633214329842317), (15844, 129, -8.004240062565256e-05, 0.0009703579692033223),
]

z = np.random.RandomState(42).standard_normal(44001)   # one draw per sheet row, t = 0 to 44 s
fx_values = []   # (sheet row, Fx)
for start, n, a, b in FX_BLOCKS:
    for i in range(start, start + n):
        fx_values.append((i + 2, float(a + b * z[i])))

with open("generated_values.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["sheet", "f (Hz) or sheet row", "Axis", "Count", "generated"])
    for f, axis, count, e in errors:
        w.writerow(["Fig. S25 and Fig. S26", f, axis, count, repr(e)])
    for row, v in fx_values:
        w.writerow(["Fig. 5c", row, "Fx", "", repr(v)])
```

- **Errors (Supplementary Figs. S25/S26).** In each group, |error| is uniform between one third and the whole of its maximum (observation 4). Signs are about half positive. The scale is fixed by the group's Fig. 4e value: `target × magnitude / mean(magnitude)`. So each group's mean |error| equals Fig. 4e to all three printed decimals (observation 1). The groups use one seed-42 stream in sheet order. Between groups, 1,848–2,081 32-bit words are used for draws not identified here; the program skips them.
- **Group sizes.** Supplementary Table 7 gives "Sample size: 3,000 per frequency (evenly distributed across 6 axes)", that is, 500 per group. The sheet has 494–499 rows per group, 119,246 in all.
- **Fx trace (Fig. 5c).** Draw *i* of `RandomState(42).standard_normal` sits in sheet row *i* + 2 throughout the 40 stretches. The constants are the screen's per-stretch fits (offset −0.0001 to 0.011 N, scale 0.00095–0.00097 N).
- The paper does not say that any of these values were simulated.

How to run and check it: see "How to reproduce".

## Published vs generated values

Built from `compare.csv` (generated rounded to 4 decimals as printed). First and last rows of the first group, the last rows of the sheet, and the start and end of the first Fx stretch:

| sheet | cell | f (Hz) | Axis | Count | published | generated |
|---|---|---|---|---|---|---|
| Fig. S25 and Fig. S26 | D2 | 1 | Fx | 1 | 0.7911 | 0.7911 |
| Fig. S25 and Fig. S26 | D3 | 1 | Fx | 2 | -0.8746 | -0.8746 |
| Fig. S25 and Fig. S26 | D4 | 1 | Fx | 3 | -0.8503 | -0.8503 |
| Fig. S25 and Fig. S26 | D497 | 1 | Fx | 496 | 0.724 | 0.7240 |
| Fig. S25 and Fig. S26 | D498 | 1 | Fx | 497 | 1.0082 | 1.0082 |
| Fig. S25 and Fig. S26 | D499 | 1 | Fx | 498 | -0.9358 | -0.9358 |
| Fig. S25 and Fig. S26 | D119246 | 40 | Mz | 497 | 2.2116 | 2.2116 |
| Fig. S25 and Fig. S26 | D119247 | 40 | Mz | 498 | -2.4096 | -2.4096 |
| Fig. 5c | B265 |  | Fx |  | -0.001 | -0.0010 |
| Fig. 5c | B266 |  | Fx |  | -0.0003 | -0.0002 |
| Fig. 5c | B267 |  | Fx |  | -0.0012 | -0.0012 |
| Fig. 5c | B477 |  | Fx |  | -0.0002 | -0.0002 |
| Fig. 5c | B478 |  | Fx |  | 0.0006 | 0.0006 |
| Fig. 5c | B479 |  | Fx |  | 0.0003 | 0.0003 |

`compare.csv` holds all 127,723 cells with the unrounded generated value and the difference.

## Figure 5c compared with the source data

| panel | plotted vertices | equal to the file's Fx within 1 ms (±0.0002 N) | largest difference | sheet rows plotted | of which reproduced |
|---|---|---|---|---|---|
| Fig. 5c force panel, Fx | 5,068 | 5,068 | 0.000122 N | 4,998 | 801 |

- Fig. 5c, force panel: the light-blue Fx path of the article PDF has 5,068 vertices. Each one equals the file's Fx value at a sample within 1 ms of its time, read from the panel's own tick marks. For 4,391 vertices only one of the three nearest samples matches. The matched samples sit a median 0.62 ms after the tick-calibrated times, within the 0.002 pt (0.4 ms) precision of the tick positions. The plotted trace is the file's column, thinned to about one sample in nine.
- Supplementary Figs. S25 and S26 are raster images of 120 small panels (absolute error against test count). They were not compared point by point; see "Not explained".

## Figure overlays

Red dots: Fx cells that `replay.py` reproduces. Blue line: all Fx rows of the file. Black `+`: vertices of the published Fx path. The article is CC BY-NC-ND 4.0, so the committed image is a replot with no published pixels. The overlay on the published panel was made locally and is not redistributed.

![Fig. 5c: Source Data Fx and the vertices of the published Fx path, replotted](overlays/figure_5c_replot.png)

Replotted from the Source Data file. Vertex positions measured from Fig. 5c of Gong et al. 2026 (CC BY-NC-ND 4.0).

## Blocks by seed

One seed (42) and two NumPy legacy generators, each started from the seed in its own program:

| seed | generator | blocks | cells reproduced | draws used (0-based) | where |
|---|---|---|---|---|---|
| 42 | NumPy `random_sample` + `choice` | 240 groups | 119,246 of 119,246 | 32-bit words 0-826,541 (draws between groups not identified) | Fig. S25/S26 sheet, `Error(%FS)`, D2:D119247 |
| 42 | NumPy `standard_normal` | 40 | 6,998 of 8,477 | 40 runs from 263 to 15,972 | Fig. 5c sheet, `Fx (N)`, B265:B15974 (draw = row - 2) |
| **total** | | 280 | 126,244 of 127,723 | | |

Both programs start at the beginning of the seed-42 stream, so the error groups and the Fx noise use overlapping stream positions through different generator calls.

## Supporting observations

From `python checks.py`:

1. Fig. 4e equals the mean |Error(%FS)| of its group, rounded to 3 decimals, for 240 of 240 groups (largest unrounded difference 4.2e-06).
2. Fig. S27 equals Fig. 4e rounded half-up to 2 decimals in 240 of 240 cells. Fig. S28's per-axis mean and SD equal the mean and SD (n−1) of the 40 Fig. 4e values for all six axes.
3. Fig. 4d's "decoupling accuracy" equals rows kept / 3,000 for 32 of 40 frequencies; the other 8 differ by one trial. The rows kept give 99.370% for forces and 99.373% for torques; the paper states 99.377% and 99.373%.
4. Within each group, min |error| / max |error| is 0.333–0.342. The smallest |error| in the sheet is 0.2159 %FS. 59,731 of 119,246 errors (50.1%) are positive.
5. Supplementary Fig. S24 sheet (1, 10, 20, 30, 40 Hz): `Measured_Load − Applied_Load` equals `Error(%FS)` × full scale / 100 within 0.001 for 14,908 of 14,908 rows. The full scale is 10 N for forces and 60, 60 and 38 mN·m for Mx, My and Mz, and both load columns are printed to 3 decimals.
6. Fig. 5c sheet: row-to-row changes of column *k* correlate with changes of seed-42 normal draws 44,001 *k* to 44,001 *k* + 44,000. The correlations are Fx 0.867, Fy 0.969, Fz 0.360, Mx 0.983, My 0.982 and Mz 0.979, against |r| ≤ 0.009 for the other stretches. The slopes are 0.00096, 0.00099 and 0.00106 N, and 0.077, 0.090 and 0.031 mN·m.
7. Fig. 5c Fx, rows 1–9,000: subtracting 0.00097 × draw lowers the SD of row-to-row changes from 1.371 mN to 0.085 mN. Shifting the draws by one row raises it to 2.394 mN.
8. Fig. 5c moments: 2,490 and 2,460 cells sit at ±0.132 (Mx), 2,372 and 2,390 at ±0.156 (My), and 2,435 and 2,369 at ±0.054 (Mz). No other magnitude occurs more than 825 times.
9. Supplementary Fig. S42's "filtered" Fx equals a 4th-order 50 Hz Butterworth `filtfilt` of the Fig. 5c Fx column (RMS difference 8.4e-07 N).
10. Fig. 6d sheet (exoskeleton stair descent, 901 rows): Fx, Fy and Fz correlate with seed-42 stretches 0, 1 and 2 (r = 0.130, 0.364, 0.152; the other 399 stretches give at most 0.024, 0.059, 0.027). Mz gives r = 0.030 for stretch 3, against at most 0.023 for the others.
11. Figure comparison: see the table above.

**Peer review** (Transparent Peer Review file, `41467_2026_75631_MOESM7_ESM.pdf`, on the [article page](https://doi.org/10.1038/s41467-026-75631-3)). In round 1, Reviewer #2 wrote that the first version claimed "99.89% accuracy over 10,000 random tests". Comment 3 was headed "“10,000 random tests” are insufficiently defined" and asked the authors to "report accuracy and magnitude error versus frequency/rate". Comment 5, on Figs. 5–6, asked for "raw vs. filtered signals". The published version reports 120,000 trials over 1–40 Hz (Figs. 4d, 4e, S24–S28) and adds the raw-versus-filtered Figs. S41–S43. The file holds the reviewer reports only; no author rebuttal text is included.

## Not explained

- **Draws between error groups.** Each group is preceded by 1,848–2,081 32-bit words of the same stream that this repository does not identify. Their number varies, as rejection sampling (for example normal draws) would make it.
- **Group sizes and Fig. 4d.** Why groups have 494–499 rows rather than 500, and why 8 of the 40 Fig. 4d accuracies differ from rows kept / 3,000 by one trial.
- **Fx baseline.** Outside the 40 stretches, and partly inside them, the Fx trace is the draw plus a slowly varying baseline (observation 7). A constant offset per stretch leaves 1,479 cells one unit off. The baseline, and the large events at about 10, 12–13, 27–31 and 42 s, are not reproduced.
- **Other Fig. 5c columns and Fig. 6d.** They follow the same stream (observations 6, 8 and 10) but are not reproduced cell by cell: their baselines are not known, and the moment columns are cut at ±0.132, ±0.156 and ±0.054.
- **Applied loads (Fig. S24).** The `Applied_Load` column is not reproduced.

## Open checks

- Identify the draws between error groups (candidates are applied loads or rejected trials) and whether they set the group sizes.
- Fit a baseline model for the Fig. 5c columns and the Fig. 6d forces.
- Compare Supplementary Figs. S24–S26 (S24 is a vector figure) and Fig. 4d/4e with the file point by point.
- Screen the other Source Data sheets with time series (Figs. 5b, 5d, S29, S48e) at more seeds and offsets. A quick test at seeds 0, 1, 42, 123 and 2024 found nothing.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `rs.randint(0, 2**16, size=k)` consumes exactly *k* 32-bit words of the Mersenne Twister. `random_sample` uses two words per double. `choice([-1, 1])` uses one word per sign (its low bit). Group 1 starts at word 2,007; later groups may start on an odd word.
- The replay kit counts 7,131 of 8,457 claimed Fx cells. It reads cells such as `0.001` (a 4-decimal value with a trailing zero) as 3-decimal and widens their tolerance. Counted at the column's 4 decimals, the same generated values reproduce 6,998.
- The kit set aside 20 Fx cells in the stretches as "held at the column's bound". They are included in the 8,477 here and are all within one unit.
- MATLAB's `rand` with `rng(42)` gives the same doubles as NumPy. MATLAB has no equivalent of the one-word `choice` signs or NumPy's polar-method normals, so the replay is NumPy only.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-4.148070711055468e-06, 0.0009695880278558044, 9258)` | — | 8727–9257 | 401 of 531 |
| F1B2 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-5.135228591234994e-05, 0.0009688143494351465, 8726)` | — | 8312–8725 | 374 of 413 |
| F1B3 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(5.9267250241634015e-05, 0.0009683304640442726, 4617)` | — | 4208–4616 | 251 of 408 |
| F1B4 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-9.572267383581027e-05, 0.0009652409003841789, 1061)` | — | 745–1060 | 218 of 316 |
| F1B5 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(1.3662782368618937e-05, 0.0009662953064019865, 9573)` | — | 9259–9572 | 265 of 314 |
| F1B6 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(2.7774326542671893e-06, 0.0009681595431148317, 2305)` | — | 2036–2304 | 236 of 267 |
| F1B7 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(7.432920213064259e-05, 0.0009663416774019352, 3982)` | — | 3717–3981 | 215 of 265 |
| F1B8 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-6.279280738522331e-05, 0.0009656052603766014, 1355)` | — | 1102–1354 | 205 of 251 |
| F1B9 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-1.0368876076005104e-05, 0.0009726979510570464, 14581)` | — | 14328–14580 | 214 of 252 |
| F1B10 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-3.0962107999598684e-05, 0.0009660351714601507, 2801)` | — | 2557–2800 | 182 of 242 |
| F1B11 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-9.830373087229909e-06, 0.0009659856372429437, 3716)` | — | 3482–3715 | 184 of 234 |
| F1B12 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-5.665119038603707e-05, 0.0009715433204780614, 13799)` | — | 13583–13798 | 201 of 216 |
| F1B13 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(1.6039730581308182e-05, 0.0009677538970610871, 478)` | — | 263–477 | 168 of 215 |
| F1B14 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(0.01096078582064485, 0.000962984103007661, 10433)` | — | 10218–10432 | 182 of 215 |
| F1B15 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-4.0664284449882176e-05, 0.0009675205181260284, 3454)` | — | 3242–3453 | 198 of 211 |
| F1B16 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(5.1296935815076484e-05, 0.0009556818598912838, 5587)` | — | 5377–5586 | 173 of 210 |
| F1B17 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-4.633213371405129e-05, 0.0009730819792143355, 13436)` | — | 13226–13435 | 172 of 209 |
| F1B18 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-3.851710301023936e-05, 0.000970070922652522, 14324)` | — | 14121–14323 | 179 of 202 |
| F1B19 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-2.681997146891648e-05, 0.0009663706962992863, 2506)` | — | 2306–2505 | 181 of 200 |
| F1B20 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-4.5752990731782175e-05, 0.000968883752009837, 14912)` | — | 14716–14911 | 185 of 196 |
| F1B21 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-7.886216221247469e-05, 0.0009683852709394393, 1539)` | — | 1356–1538 | 165 of 183 |
| F1B22 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-7.016232074196005e-06, 0.0009658393496408367, 1934)` | — | 1751–1933 | 161 of 182 |
| F1B23 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-1.2292142449287736e-05, 0.0009665673566823927, 15162)` | — | 14984–15161 | 145 of 178 |
| F1B24 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(0.005983265755895697, 0.0009736188519650679, 12423)` | — | 12246–12422 | 143 of 177 |
| F1B25 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(4.090258693654895e-05, 0.0009633214329842317, 15730)` | — | 15561–15729 | 157 of 168 |
| F1B26 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(4.730513163161218e-05, 0.0009661799194768296, 646)` | — | 479–645 | 156 of 167 |
| F1B27 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(7.005207019123772e-05, 0.000968315352041277, 6518)` | — | 6351–6517 | 151 of 165 |
| F1B28 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(1.579490060191472e-05, 0.000952093306609395, 15487)` | — | 15323–15486 | 145 of 164 |
| F1B29 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-3.396147853624839e-05, 0.0009676654267265543, 5157)` | — | 4998–5156 | 144 of 159 |
| F1B30 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(5.067897749959921e-05, 0.0009719197976394478, 6891)` | — | 6739–6890 | 143 of 151 |
| F1B31 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(7.34143972084485e-05, 0.0009670267992203004, 4198)` | — | 4048–4197 | 123 of 149 |
| F1B32 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(4.591951966694903e-06, 0.0009667209521616673, 6058)` | — | 5908–6057 | 104 of 150 |
| F1B33 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-4.8985372298047865e-05, 0.000965380967024607, 8024)` | — | 7875–8023 | 127 of 148 |
| F1B34 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(0.0059445833505290605, 0.0009686551100125307, 12245)` | — | 12099–12244 | 139 of 146 |
| F1B35 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(5.74e-05, 0.0009691, 6663)` | — | 6519–6662 | 143 of 143 |
| F1B36 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-1.6e-05, 0.00097, 7096)` | — | 6959–7095 | 137 of 137 |
| F1B37 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-6.152800746014456e-05, 0.0009611787656529978, 1750)` | — | 1616–1749 | 116 of 134 |
| F1B38 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(6.577924941348692e-05, 0.0009656278422862875, 3152)` | — | 3018–3151 | 128 of 134 |
| F1B39 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-8.004240062565256e-05, 0.0009703579692033223, 15973)` | — | 15844–15972 | 119 of 129 |
| F1B40 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.normal(-1.6267547591889183e-05, 0.0009639309083084564, 4997)` | — | 4871–4996 | 101 of 126 |
| F2B1 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `0.4159 + 0.8318 * np.random.random_sample(6474)` | `rng(42)`, then `0.4159 + 0.8318 * rand(6474, 1)` | 6462–6473 | 12 of 12 |
| F2B2 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `-0.42002 + -0.84004 * np.random.random_sample(8182)` | — | 8172–8181 | 10 of 10 |
| F2B3 | 41467_2026_75631_MOESM8_ESM.xlsx | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `-0.420023 + -0.840034 * np.random.random_sample(8309)` | — | 8299–8308 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `generate.py` | the generating program above; writes `generated_values.csv` |
| `replay.py` | runs `generate.py`, compares every cell, writes `compare.csv` |
| `compare.csv` | sheet, cell, identifiers, published, generated (unrounded), diff |
| `checks.py` | observations 1–11 |
| `make_overlays.py` | Fig. 5c path extraction, `figure_comparison.csv`, `overlays/figure_5c_replot.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `blocks_by_seed.py` | prints the "Blocks by seed" table |
| `transcribe.py` | writes the CSV transcriptions from the Source Data workbook |
| `fig5c_source_data.csv`, `figS25_S26_error.csv` | the two sheets with reproduced cells |
| `fig4d_accuracy.csv`, `fig4e_average_amplitude_error.csv`, `figS27_average_amplitude_error.csv`, `figS28_mean_sd.csv`, `figS24_applied_measured.csv`, `figS42_filtered_fx.csv` (Fx only), `fig6d_source_data.csv` | other sheets used by `checks.py` |
| `figure_comparison.csv` | Fig. 5c comparison counts |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was supported in part by the National Natural Science Foundation of China (T2522019, 12472019), in part by the AI for Science Seed Program of Shanghai Jiao Tong University (2025AI4S-QY06), in part by A*STAR under its RIE2025 Manufacturing, Trade and Connectivity (MTC) Young Individual Research Grant (M25N8c0140), in part by the Shanghai Magnolia Talent Plan Pujiang Project (24PJD045), in part by the Startup Fund for Young Faculty at SJTU (SFYF at SJTU), and in part by the Oceanic interdisciplinary Program of Shanghai Jiao Tong University (SL2023MS006)."
