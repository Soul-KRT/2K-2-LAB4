import pandas as pd  # pip install pandas openpyxl


def main():
    url = "https://raw.githubusercontent.com/mledoze/countries/master/dist/countries.csv"
    df = pd.read_csv(url, sep=",")  # ВАЖНО: разделитель запятая

    print("Колонки:", list(df.columns))

    # теперь имена колонок нормальные:
    # 'name.common', 'name.official', ..., 'population', 'area', 'latlng', 'borders', 'capital', 'currencies'

    name_col = "name.common"
    pop_col = "population"
    area_col = "area"
    lang_col = "languages"
    borders_col = "borders"
    latlng_col = "latlng"
    capital_col = "capital"
    currency_col = "currencies"

    # короткое имя
    df["name_short"] = df[name_col].astype(str)

    # широта/долгота
    latlng_split = df[latlng_col].astype(str).str.split(",", expand=True)
    df["lat"] = pd.to_numeric(latlng_split[0], errors="coerce")
    df["lng"] = pd.to_numeric(latlng_split[1], errors="coerce")

    # 1) 10 самых маленьких и самых больших по территории
    smallest_area = df.sort_values(area_col).head(10)
    largest_area = df.sort_values(area_col, ascending=False).head(10)

    print("\n10 самых маленьких по территории:")
    print(smallest_area[["name_short", area_col]])

    print("\n10 самых больших по территории:")
    print(largest_area[["name_short", area_col]])

    # 2) 10 самых маленьких и самых больших по населению
    smallest_pop = df.sort_values(pop_col).head(10)
    largest_pop = df.sort_values(pop_col, ascending=False).head(10)

    print("\n10 самых маленьких по населению:")
    print(smallest_pop[["name_short", pop_col]])

    print("\n10 самых больших по населению:")
    print(largest_pop[["name_short", pop_col]])

    # 3) франкоязычные страны
    franco = df[df[lang_col].astype(str).str.contains("French", na=False)]
    print("\nФранкоязычные страны:")
    print(franco[["name_short", lang_col]])

    # 4) островные государства (нет границ)
    islands = df[df[borders_col].isna() | (df[borders_col] == "")]
    print("\nОстровные государства:")
    print(islands[["name_short", borders_col]])

    # 5) южное полушарие
    south = df[df["lat"] < 0]
    print("\nСтраны южного полушария (lat < 0):")
    print(south[["name_short", "lat", "lng"]])

    # Группировки
    df["first_letter"] = df["name_short"].str[0]
    print("\nКоличество стран по первой букве:")
    print(df.groupby("first_letter")["name_short"].count())

    df["pop_group"] = pd.cut(df[pop_col],
                             [0, 1_000_000, 50_000_000, 2_000_000_000],
                             labels=["малые", "средние", "крупные"],
                             include_lowest=True)
    print("\nГруппировка по населению:")
    print(df.groupby("pop_group")["name_short"].count())

    df["area_group"] = pd.cut(df[area_col],
                              [0, 10_000, 500_000, 20_000_000],
                              labels=["малые", "средние", "крупные"],
                              include_lowest=True)
    print("\nГруппировка по территории:")
    print(df.groupby("area_group")["name_short"].count())

    # Excel
    df_out = df[["name_short", capital_col, pop_col, area_col,
                 currency_col, "lat", "lng"]].copy()
    df_out.columns = ["name", "capital", "population", "area",
                      "currency", "lat", "lng"]
    df_out.to_excel("countries_selected.xlsx", index=False)
    print("\nФайл countries_selected.xlsx сохранён.")


if __name__ == "__main__":
    main()
