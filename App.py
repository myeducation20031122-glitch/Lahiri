import streamlit as st
import swisseph as swe
from datetime import datetime, timezone as tz
import pytz
import pandas as pd
import numpy as np
import svgwrite
from io import BytesIO
import base64

# -------------------- සැකසුම් --------------------
swe.set_sid_mode(swe.SIDM_LAHIRI)  # Lahiri Ayanamsa
swe.set_ephe_path(".")  # Swiss Ephemeris data files තිබෙන පාර

st.set_page_config(page_title="සිංහල ජ්‍යොතිෂ පරිගණකය", page_icon="🌙", layout="wide")

# -------------------- නියත දත්ත --------------------
PLANET_IDS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE,
    "Ketu": swe.TRUE_NODE
}

ZODIAC_SIGNS = [
    'මේෂ', 'වෘෂභ', 'මිථුන', 'කටක', 'සිංහ', 'කන්‍යා',
    'තුලා', 'වෘශ්චික', 'ධනු', 'මකර', 'කුම්භ', 'මීන'
]

NAKSHATRA_NAMES = [
    'අශ්විනී', 'භරණී', 'කෘත්තිකා', 'රෝහිණී', 'මෘගශීර්ෂ', 'ආර්ද්‍රා',
    'පුනර්වසු', 'පුෂ්‍ය', 'ආශ්ලේෂා', 'මාඝා', 'පුබ්බඵල්ගුනී', 'උත්තරඵල්ගුනී',
    'හස්ත', 'චිත්‍රා', 'ස්වාති', 'විශාඛා', 'අනුරාධා', 'ජ්‍යෙෂ්ඨා',
    'මූලා', 'පුර්වාෂාඪ', 'උත්තරාෂාඪ', 'ශ්‍රවණ', 'ධනිෂ්ඨා', 'ශතභිෂා',
    'පුර්වභාද්‍රපද', 'උත්තරභාද්‍රපද', 'රේවතී'
]

NAKSHATRA_LETTERS = {
    'අශ්විනී': ['චු', 'චේ', 'චෝ', 'ලා'],
    'භරණී': ['ලී', 'ලු', 'ලේ', 'ලෝ'],
    'කෘත්තිකා': ['අ', 'ඉ', 'උ', 'එ'],
    'රෝහිණී': ['ඔ', 'වා', 'වී', 'වු'],
    'මෘගශීර්ෂ': ['වේ', 'වෝ', 'කා', 'කී'],
    'ආර්ද්‍රා': ['කු', 'ඝ', 'ඞ', 'ඡ'],
    'පුනර්වසු': ['කේ', 'කෝ', 'හා', 'හී'],
    'පුෂ්‍ය': ['හු', 'හේ', 'හෝ', 'ඩා'],
    'ආශ්ලේෂා': ['ඩී', 'ඩු', 'ඩේ', 'ඩෝ'],
    'මාඝා': ['මා', 'මී', 'මු', 'මේ'],
    'පුබ්බඵල්ගුනී': ['මෝ', 'ටා', 'ටී', 'ටු'],
    'උත්තරඵල්ගුනී': ['ටේ', 'ටෝ', 'පා', 'පී'],
    'හස්ත': ['පු', 'ෂ', 'ණ', 'ඨ'],
    'චිත්‍රා': ['පේ', 'පෝ', 'රා', 'රී'],
    'ස්වාති': ['රු', 'රේ', 'රෝ', 'තා'],
    'විශාඛා': ['තී', 'තු', 'තේ', 'තෝ'],
    'අනුරාධා': ['නා', 'නී', 'නු', 'නේ'],
    'ජ්‍යෙෂ්ඨා': ['නෝ', 'යා', 'යී', 'යු'],
    'මූලා': ['යේ', 'යෝ', 'භා', 'භී'],
    'පුර්වාෂාඪ': ['භු', 'ධා', 'ඵ', 'ඨ'],
    'උත්තරාෂාඪ': ['භේ', 'භෝ', 'ජා', 'ජී'],
    'ශ්‍රවණ': ['ජු', 'ජේ', 'ජෝ', 'ඛ'],
    'ධනිෂ්ඨා': ['ගා', 'ගී', 'ගු', 'ගේ'],
    'ශතභිෂා': ['ගෝ', 'සා', 'සී', 'සු'],
    'පුර්වභාද්‍රපද': ['සේ', 'සෝ', 'දා', 'දී'],
    'උත්තරභාද්‍රපද': ['දු', 'ථ', 'ඣ', 'ඤ'],
    'රේවතී': ['දේ', 'දෝ', 'ච', 'චී']
}

TITHI_NAMES = [
    'ප්‍රතිපද', 'ද්විතීය', 'තෘතීය', 'චතුර්ථී', 'පඤ්චමී', 'ෂෂ්ඨී',
    'සප්තමී', 'අෂ්ටමී', 'නවමී', 'දශමී', 'ඒකාදශී', 'ද්වාදශී',
    'ත්‍රයෝදශී', 'චතුර්දශී', 'පූර්ණිමා', 'අමාවක'
]

YOGA_NAMES = [
    'විෂ්කුම්භ', 'ප්‍රීති', 'ආයුෂ්මත්', 'සෞභාග්‍ය', 'ශෝභන', 'අතිගණ්ඩ',
    'සුකර්ම', 'ධෘති', 'ශූල', 'ගණ්ඩ', 'වෘද්ධි', 'ධ්‍රැව',
    'ව්‍යාඝාත', 'හර්ෂණ', 'වජ්‍ර', 'සිද්ධි', 'ව්‍යතීපාත', 'වරීයාන්',
    'පරිඝ', 'ශිව', 'සිද්ධ', 'සාධ්‍ය', 'ශුභ', 'ශුක්ල',
    'බ්‍රහ්ම', 'ඉන්ද්‍ර', 'වෛධෘති'
]

KARANA_NAMES = [
    'බව', 'බාලව', 'කෞලව', 'තෛතිල', 'ගර', 'වාණිජ',
    'විෂ්ටි', 'ශකුනි', 'චතුෂ්පාද', 'නාග', 'කිංස්තුඝ්න'
]

DASHA_LORDS = ["කේතු", "ශුක්‍ර", "රවි", "චන්ද්‍ර", "කුජ", "රාහු", "ගුරු", "ශනි", "බුධ"]
DASHA_YEARS = [7, 20, 6, 10, 7, 18, 16, 19, 17]

# -------------------- සහායක ශ්‍රිත --------------------
def get_zodiac_sign(lon):
    return ZODIAC_SIGNS[int(lon // 30) % 12]

def get_nakshatra_and_pada(lon):
    nak_span = 13 + 1/3
    nak_index = int(lon // nak_span)
    nakshatra = NAKSHATRA_NAMES[nak_index]
    degree_in_nak = lon % nak_span
    pada = int(degree_in_nak // (nak_span / 4)) + 1
    return {"nakshatra": nakshatra, "pada": pada, "nak_index": nak_index}

def jd_from_datetime(dt):
    # dt should be UTC datetime
    return swe.julday(dt.year, dt.month, dt.day, dt.hour + dt.minute/60.0, swe.GREG_CAL)

def calculate_panchanga(sun_lon, moon_lon):
    diff = (moon_lon - sun_lon) % 360
    tithi_index = int(diff // 12)
    if tithi_index == 14:
        tithi_name = 'පූර්ණිමා'
    elif tithi_index == 29:
        tithi_name = 'අමාවක'
    else:
        tithi_name = TITHI_NAMES[tithi_index % 15]
    paksha = 'ශුක්ල' if tithi_index < 15 else 'ක්‍රිෂ්ණ'

    moon_nak = get_nakshatra_and_pada(moon_lon)
    yoga_index = int(((sun_lon + moon_lon) % 360) // (13 + 1/3))
    yoga = YOGA_NAMES[yoga_index % len(YOGA_NAMES)]
    karana_index = int((diff // 6) % 11)
    karana = KARANA_NAMES[karana_index]

    return {
        "tithi": tithi_name,
        "paksha": paksha,
        "nakshatra": moon_nak["nakshatra"],
        "nakshatra_pada": moon_nak["pada"],
        "yoga": yoga,
        "karana": karana
    }

def calculate_vimshottari_dasha(moon_lon):
    nak_span = 13 + 1/3
    nak_index = int(moon_lon // nak_span)
    lord_index = nak_index % 9
    current_lord = DASHA_LORDS[lord_index]
    full_years = DASHA_YEARS[lord_index]
    degree_in_nak = moon_lon % nak_span
    remaining_deg = nak_span - degree_in_nak
    balance_years = (remaining_deg / nak_span) * full_years

    next_dashas = []
    for i in range(1, 4):
        next_index = (lord_index + i) % 9
        next_dashas.append({"lord": DASHA_LORDS[next_index], "years": DASHA_YEARS[next_index]})
    return {
        "current_lord": current_lord,
        "balance_years": round(balance_years, 2),
        "full_period_years": full_years,
        "next_dashas": next_dashas
    }

def calculate_houses(asc_lon):
    asc_sign_index = int(asc_lon // 30)
    houses = {}
    for i in range(1, 13):
        sign_index = (asc_sign_index + i - 1) % 12
        houses[i] = ZODIAC_SIGNS[sign_index]
    return houses

def calculate_planetary_positions(jd):
    planets = {}
    for name, pid in PLANET_IDS.items():
        result = swe.calc_ut(jd, pid, swe.FLG_SIDEREAL)
        lon = result[0] % 360
        if name == "Ketu":
            lon = (lon + 180) % 360
        retrograde = result[2] < 0  # speed negative?
        nak_info = get_nakshatra_and_pada(lon)
        planets[name] = {
            "longitude": round(lon, 2),
            "sign": get_zodiac_sign(lon),
            "degree_in_sign": round(lon % 30, 2),
            "retrograde": retrograde,
            "nakshatra": nak_info["nakshatra"],
            "nakshatra_pada": nak_info["pada"]
        }
    return planets

def get_next_sign_change(jd, planet_id, current_lon):
    current_sign = int(current_lon // 30)
    next_sign = (current_sign + 1) % 12
    target_lon = next_sign * 30
    # Use swe_solcross_ut approximation (we implement simple search)
    jd_end = jd + 365  # max one year
    step = 0.5  # days
    search_jd = jd
    while search_jd < jd_end:
        pos = swe.calc_ut(search_jd, planet_id, swe.FLG_SIDEREAL)[0] % 360
        if int(pos // 30) != current_sign:
            planet_name = [k for k, v in PLANET_IDS.items() if v == planet_id][0]
            return {
                "planet": planet_name,
                "from_sign": ZODIAC_SIGNS[current_sign],
                "to_sign": ZODIAC_SIGNS[int(pos // 30)],
                "transit_jd": search_jd,
                "transit_date": swe.revjul(search_jd, swe.GREG_CAL),
                "days_remaining": round(search_jd - jd, 2)
            }
        search_jd += step
    return None

def calculate_all_transits(jd):
    transits = []
    for name, pid in PLANET_IDS.items():
        if name == "Ketu":
            continue
        current_lon = swe.calc_ut(jd, pid, swe.FLG_SIDEREAL)[0] % 360
        transit = get_next_sign_change(jd, pid, current_lon)
        if transit:
            # Convert revjul tuple to readable string
            y, m, d, h, _ = transit["transit_date"]
            dt_str = f"{int(y)}-{int(m):02d}-{int(d):02d} {int(h):02d}:00"
            transit["transit_date_str"] = dt_str
            transits.append(transit)
    transits.sort(key=lambda x: x["days_remaining"])
    return transits

def generate_south_indian_chart_svg(asc_lon, planets):
    asc_sign = int(asc_lon // 30)
    house_signs = [(asc_sign + i) % 12 for i in range(12)]

    planet_symbols = {"Sun": "☉", "Moon": "☽", "Mars": "♂", "Mercury": "☿",
                      "Jupiter": "♃", "Venus": "♀", "Saturn": "♄", "Rahu": "☊", "Ketu": "☋"}
    occupants = [[] for _ in range(12)]
    for name, data in planets.items():
        sign_idx = int(data["longitude"] // 30)
        occupants[sign_idx].append(planet_symbols.get(name, name[:2]))

    # South Indian style positions (center, top, right, bottom, left)
    # We'll draw a simple grid
    svg = svgwrite.Drawing(size=(400, 400))
    svg.add(svg.rect(insert=(0,0), size=(400,400), fill='white', stroke='black', stroke_width=2))
    # Grid lines
    for x in [133, 267]:
        svg.add(svg.line(start=(x,0), end=(x,400), stroke='black', stroke_width=1.5))
    for y in [133, 267]:
        svg.add(svg.line(start=(0,y), end=(400,y), stroke='black', stroke_width=1.5))
    svg.add(svg.rect(insert=(133,133), size=(134,134), fill='#f9f9f9', stroke='black', stroke_width=1.5))

    # House positions (12 points)
    house_pos = [
        (200,66), (333,66), (333,200), (333,333),
        (200,333), (66,333), (66,200), (66,66),
        (133,200), (267,200), (200,133), (200,267)
    ]
    for h in range(1,13):
        sign_idx = house_signs[h-1]
        cx, cy = house_pos[h-1]
        svg.add(svg.text(ZODIAC_SIGNS[sign_idx], insert=(cx, cy-8), font_size=11, text_anchor="middle", fill="#333"))
        if occupants[sign_idx]:
            svg.add(svg.text(" ".join(occupants[sign_idx]), insert=(cx, cy+12), font_size=14, font_weight="bold", text_anchor="middle", fill="#c00"))
        svg.add(svg.text(str(h), insert=(cx-20, cy-20), font_size=10, text_anchor="middle", fill="#888"))
    return svg.tostring()

# -------------------- Streamlit UI --------------------
st.title("🌙 සිංහල ජ්‍යොතිෂ පරිගණකය ☀️")
st.markdown("පංචාංගය, ග්‍රහ පිහිටීම්, දශා, ගෝචර පුරෝකථන සහ කේන්ද්‍ර සටහන්")

col1, col2 = st.columns(2)
with col1:
    date_val = st.date_input("දිනය", datetime.now().date())
    time_val = st.time_input("වේලාව", datetime.now().time())
    lat = st.number_input("අක්ෂාංශය (උත්තර)", value=7.8731, format="%.4f")
    lon = st.number_input("දේශාංශය (නැගෙනහිර)", value=80.7718, format="%.4f")
with col2:
    tz_offset = st.number_input("වේලා කලාපය (UTC වලින් පැය)", value=5.5, step=0.5)
    calc_type = st.radio("ගණනය කිරීමේ වර්ගය", ["වත්මන් කේන්ද්‍රය", "අනාගත/අතීත කේන්ද්‍රය"])
    if calc_type == "අනාගත/අතීත කේන්ද්‍රය":
        future_dt = st.datetime_input("වෙනත් දින වේලාවක් (UTC)", datetime.now())
    st.markdown("---")

if st.button("✨ කේන්ද්‍රය ගණනය කරන්න", type="primary"):
    with st.spinner("ගණනය වෙමින්..."):
        # Prepare UTC datetime
        local_dt = datetime.combine(date_val, time_val)
        local_tz = pytz.FixedOffset(tz_offset * 60)
        local_dt = local_tz.localize(local_dt)
        utc_dt = local_dt.astimezone(pytz.UTC).replace(tzinfo=None)
        jd = jd_from_datetime(utc_dt)

        if calc_type == "අනාගත/අතීත කේන්ද්‍රය":
            # override with custom future_dt (assumed UTC)
            utc_dt = future_dt.replace(tzinfo=None)
            jd = jd_from_datetime(utc_dt)

        # Calculate all
        planets = calculate_planetary_positions(jd)
        houses_res = swe.houses_ex(jd, swe.FLG_SIDEREAL, lat, lon, b'P')
        asc_lon = houses_res[0][0] % 360
        houses = calculate_houses(asc_lon)
        panchang = calculate_panchanga(planets["Sun"]["longitude"], planets["Moon"]["longitude"])
        dasha = calculate_vimshottari_dasha(planets["Moon"]["longitude"])
        transits = calculate_all_transits(jd)
        moon_nak = get_nakshatra_and_pada(planets["Moon"]["longitude"])
        starting_letter = NAKSHATRA_LETTERS.get(moon_nak["nakshatra"], [""])[moon_nak["pada"]-1]
        chart_svg = generate_south_indian_chart_svg(asc_lon, planets)

        # Display results
        st.success("ගණනය කිරීම සාර්ථකයි!")

        tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 කේන්ද්‍ර විස්තර", "🌙 පංචාංගය", "🌀 දශා භුක්ති", "🚀 ගෝචර (Transits)", "🖼️ කේන්ද්‍ර සටහන"])

        with tab1:
            st.subheader("ලග්නය")
            st.write(f"**{get_zodiac_sign(asc_lon)}** - අංශක {asc_lon % 30:.2f}")

            st.subheader("ග්‍රහ පිහිටීම්")
            planets_df = pd.DataFrame([
                {
                    "ග්‍රහයා": name,
                    "රාශිය": data["sign"],
                    "අංශක": data["degree_in_sign"],
                    "වක්‍රී": "ඔව්" if data["retrograde"] else "නැත",
                    "නැකත": f"{data['nakshatra']} පාද {data['nakshatra_pada']}"
                } for name, data in planets.items()
            ])
            st.dataframe(planets_df, use_container_width=True)

            st.subheader("භාව (Houses)")
            houses_df = pd.DataFrame([{"භාවය": i, "රාශිය": sign} for i, sign in houses.items()])
            st.dataframe(houses_df, use_container_width=True)

        with tab2:
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("තිථිය", panchang["tithi"])
                st.metric("පක්ෂය", panchang["paksha"])
                st.metric("යෝගය", panchang["yoga"])
            with col_b:
                st.metric("නැකත", panchang["nakshatra"])
                st.metric("නැකත පාදය", panchang["nakshatra_pada"])
                st.metric("කරණ", panchang["karana"])
                st.metric("ආරම්භක අකුර", starting_letter)

        with tab3:
            st.subheader("විම්ශෝත්තරී දශා")
            st.metric("වර්තමාන දශාව", dasha["current_lord"])
            st.metric("ඉතිරි වසර", f"{dasha['balance_years']} / {dasha['full_period_years']}")
            st.write("**ඊළඟ දශා:**")
            for nd in dasha["next_dashas"]:
                st.write(f"- {nd['lord']} : {nd['years']} වසර")

        with tab4:
            st.subheader("ඉදිරි ග්‍රහ මාරු (Sign Transits)")
            if transits:
                transits_df = pd.DataFrame([
                    {
                        "ග්‍රහයා": t["planet"],
                        "වර්තමාන රාශිය": t["from_sign"],
                        "මාරු වන රාශිය": t["to_sign"],
                        "ඉතිරි දින": t["days_remaining"],
                        "මාරු දිනය": t["transit_date_str"]
                    } for t in transits
                ])
                st.dataframe(transits_df, use_container_width=True)
            else:
                st.info("ඉදිරි මාස 1ක් තුළ ග්‍රහ මාරු හමු නොවීය.")

        with tab5:
            st.subheader("දක්ෂිණාදි කේන්ද්‍ර සටහන (South Indian Chart)")
            st.components.v1.html(chart_svg, height=450, width=450)

        # Raw data option
        with st.expander("JSON ආකාරයෙන් සම්පූර්ණ දත්ත"):
            import json
            result_json = {
                "ascendant": {"sign": get_zodiac_sign(asc_lon), "longitude": asc_lon},
                "planets": planets,
                "houses": houses,
                "panchanga": panchang,
                "dasha": dasha,
                "transits": transits,
                "nakshatra_letter": starting_letter
            }
            st.json(result_json)

st.markdown("---")
st.caption("විමශෝත්තරී දශා, ලාහිරි අයනාංශය සහ ස්විස් එෆෙමරිස් මත පදනම් වේ. සියලු අයිතිවාසිකම් ඇවිරිණි.")
