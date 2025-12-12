library(sf)
library(tidyverse)

# Read original map data
map <- st_read("roc-map/V5_1926_prov_pgn_gbk.shp", options = "ENCODING=GBK", quiet = TRUE)

# Modify province names: "Xikang" for "Chuanbian", "Tibet" for "Xizang", "Mongolia" for "Menggu"
# map$NAME_PY <- gsub("Chuanbian", "Xikang", map$NAME_PY)
map$NAME_PY <- gsub("Xizang", "Tibet", map$NAME_PY)
map$NAME_PY <- gsub("Menggu", "Mongolia", map$NAME_PY)

# Create coordinates data frame for major cities
major_cities <- data.frame(
  city = c("北京", "上海", "天津", "重庆", "南京", "广州", "西安", "兰州", "香港"),
  city_en = c("Beijing", "Shanghai", "Tianjin", "Chongqing", "Nanjing", "Guangzhou", "Xi’an", "Lanzhou", "Hong Kong"),
  longitude = c(116.4074, 121.4737, 117.1993, 106.5528, 118.7969, 113.2644, 108.9402, 103.8343, 114.1694),
  latitude = c(39.9042, 31.2304, 39.0851, 29.5630, 32.0603, 23.1291, 34.3416, 36.0611, 22.3193),
  province = c("北京", "上海", "河北", "四川", "江苏", "广东", "陕西", "甘肃", "香港")
)

# Read province frequency data
province_data <- read_csv("data/clean_data.csv", locale = locale(encoding = "UTF-8"), show_col_types = FALSE)

# Define city-province mapping
city_province_mapping <- tibble(
  city = c("北京", "北平", "上海", "天津", "重庆", "南京", "广州", "西安", "兰州", "香港"),
  province = c("北京", "北京", "上海", "河北", "四川", "江苏", "广东", "陕西", "甘肃", "香港")
)

# Process city occurrences
city_counts <- province_data %>%
  mutate(publication_province = strsplit(as.character(publication_province), ",")) %>%
  unnest(publication_province) %>%
  mutate(publication_province = trimws(publication_province)) %>%
  filter(publication_province %in% city_province_mapping$city) %>%
  count(publication_province, name = "occurrence") %>%
  left_join(city_province_mapping, by = c("publication_province" = "city")) %>%
  rename(city = publication_province)

# Combine Beijing and Beiping counts
beijing_combined <- city_counts %>%
  filter(city %in% c("北京", "北平")) %>%
  summarise(occurrence = sum(occurrence)) %>%
  mutate(city = "北京", province = "北京")

# Update city_counts with combined Beijing data
city_counts <- city_counts %>%
  filter(!(city %in% c("北京", "北平"))) %>%
  bind_rows(beijing_combined)

# Merge city data with coordinates
city_data <- major_cities %>%
  left_join(city_counts, by = "city") %>%
  mutate(occurrence = ifelse(is.na(occurrence), 0, occurrence))

# Convert city coordinates to sf objects
city_sf <- st_as_sf(city_data, coords = c("longitude", "latitude"), crs = 4326)
city_sf <- st_transform(city_sf, st_crs(map))

# Create dataframe for cities requiring arrow annotations
arrow_cities <- data.frame(
  city_en = c("Tianjin", "Hong Kong"),
  occurrence = c(
    city_data$occurrence[city_data$city_en == "Tianjin"],
    city_data$occurrence[city_data$city_en == "Hong Kong"]
  ),
  orig_lon = c(
    city_data$longitude[city_data$city_en == "Tianjin"],
    city_data$longitude[city_data$city_en == "Hong Kong"]
  ),
  orig_lat = c(
    city_data$latitude[city_data$city_en == "Tianjin"],
    city_data$latitude[city_data$city_en == "Hong Kong"]
  ),
  label_lon = c(119.8, 116.0),
  label_lat = c(38.5, 20.5)
)

# Convert arrow cities to sf objects
arrow_cities_sf <- st_as_sf(arrow_cities, coords = c("label_lon", "label_lat"), crs = 4326)
arrow_cities_sf <- st_transform(arrow_cities_sf, st_crs(map))
arrow_endpoints <- st_as_sf(arrow_cities, coords = c("orig_lon", "orig_lat"), crs = 4326)
arrow_endpoints <- st_transform(arrow_endpoints, st_crs(map))

# Calculate arrow positions
arrow_coords <- data.frame(
  city_en = arrow_cities$city_en,
  label_x = st_coordinates(arrow_cities_sf)[,1],
  label_y = st_coordinates(arrow_cities_sf)[,2],
  city_x = st_coordinates(arrow_endpoints)[,1],
  city_y = st_coordinates(arrow_endpoints)[,2]
)

# Create modified start points for arrows
arrow_start_points <- data.frame(
  city_en = c("Tianjin", "Hong Kong"),
  start_x = c(
    arrow_coords$label_x[arrow_coords$city_en == "Tianjin"] * 0.5 +
      arrow_coords$city_x[arrow_coords$city_en == "Tianjin"] * 0.5 - 0.3,
    arrow_coords$label_x[arrow_coords$city_en == "Hong Kong"] * 0.6 +
      arrow_coords$city_x[arrow_coords$city_en == "Hong Kong"] * 0.4 - 1.0
  ),
  start_y = c(
    arrow_coords$label_y[arrow_coords$city_en == "Tianjin"] * 0.5 +
      arrow_coords$city_y[arrow_coords$city_en == "Tianjin"] * 0.5 - 0.3,
    arrow_coords$label_y[arrow_coords$city_en == "Hong Kong"] * 0.6 +
      arrow_coords$city_y[arrow_coords$city_en == "Hong Kong"] * 0.4 + 1.0
  )
)

# Complete arrow coordinates data
arrow_coords <- arrow_coords %>%
  left_join(arrow_start_points, by = "city_en")

# Filter cities not needing arrows
city_sf_filtered <- city_sf %>%
  filter(!(city_en %in% c("Tianjin", "Hong Kong")))

# Process province data
province_counts <- province_data %>%
  mutate(publication_province = strsplit(as.character(publication_province), ",")) %>%
  unnest(publication_province) %>%
  mutate(publication_province = trimws(publication_province)) %>%
  filter(!(publication_province %in% c("不详", "国外")) &
         !(publication_province %in% city_province_mapping$city)) %>%
  count(publication_province, name = "occurrence") %>%
  rename(NAME_CH = publication_province)

# Add city occurrences to corresponding provinces (except Beijing, Shanghai)
cities_to_provinces <- city_counts %>%
  filter(!(city %in% c("北京", "上海"))) %>%
  group_by(province) %>%
  summarise(city_occurrence = sum(occurrence))

# Update province counts with city data
province_counts <- province_counts %>%
  left_join(tibble(NAME_CH = cities_to_provinces$province,
                  city_occurrence = cities_to_provinces$city_occurrence),
           by = "NAME_CH") %>%
  mutate(city_occurrence = replace_na(city_occurrence, 0),
         occurrence = occurrence + city_occurrence) %>%
  select(-city_occurrence)

# Add Beijing and Shanghai to province counts
beijing_count <- city_counts %>% filter(city == "北京") %>% pull(occurrence)
shanghai_count <- city_counts %>% filter(city == "上海") %>% pull(occurrence)

if(beijing_count > 0) {
  province_counts <- province_counts %>% add_row(NAME_CH = "北京", occurrence = beijing_count)
}
if(shanghai_count > 0) {
  province_counts <- province_counts %>% add_row(NAME_CH = "上海", occurrence = shanghai_count)
}

# Merge frequency data with map
map_with_data <- map %>%
  left_join(province_counts, by = "NAME_CH") %>%
  mutate(
    occurrence = ifelse(is.na(occurrence), 0, occurrence),
    fill_color = case_when(
      occurrence == 0 ~ "No Data",
      occurrence < 20 ~ "1–19",
      occurrence < 100 ~ "20–99",
      occurrence < 500 ~ "100–499",
      occurrence < 1000 ~ "500–999",
      occurrence >= 1000 ~ ">=1000"
    ),
    fill_color = factor(fill_color, levels = c("No Data", "1–19", "20–99", "100–499", "500–999", ">=1000"))
  )

# Define Northwestern provinces
northwestern_provinces <- c("Gansu", "Shaanxi", "Qinghai", "Ningxia", "Xinjiang", "Suiyuan", "Mongolia")

# Add Northwestern flag to map data
map_with_data <- map_with_data %>%
  mutate(is_northwestern = NAME_PY %in% northwestern_provinces)

# Define provinces needing custom labels
problematic_provinces <- c("Jilin", "Chahar", "Liaoning", "Sichuan", "Shaanxi", "Anhui", "Jiangsu", "Guangdong", "Hebei", "Gansu")

# Create custom province coordinates
province_label_coords <- data.frame(
  province_name = problematic_provinces,
  longitude = c(128.0, 115.0, 124.0, 105.0, 109.0, 117.3, 119.0, 114.6, 115.5, 96.0),
  latitude = c(44.5, 43.5, 41.5, 31.0, 37.2, 30.7, 34.1, 24.0, 38.3, 40.5)
)

# Convert to sf for plotting
province_label_sf <- st_as_sf(province_label_coords, coords = c("longitude", "latitude"), crs = 4326) %>%
  st_transform(st_crs(map))

# Create the map
p <- ggplot() +
  # Plot provinces with fill color representing article frequency
  geom_sf(data = map_with_data, aes(fill = fill_color), color = "black", size = 0.3) +

  # Add border for Northwestern provinces
  geom_sf(data = map_with_data %>% filter(is_northwestern),
          fill = NA, color = "#FF7F00", size = 1.5, alpha = 0.8,
          aes(linetype = "Northwest Provinces")) +

  # Add regular province labels
  geom_label(
    data = st_coordinates(st_centroid(st_geometry(map_with_data %>% filter(!NAME_PY %in% problematic_provinces)))) %>%
      as.data.frame() %>%
      bind_cols(map_with_data %>% filter(!NAME_PY %in% problematic_provinces) %>% st_drop_geometry() %>% select(NAME_PY)),
    aes(x = X, y = Y, label = NAME_PY),
    size = 2.5, fontface = "plain", label.size = 0.2,
    label.padding = unit(0.2, "lines"), fill = "white", alpha = 0.8
  ) +

  # Add custom province labels
  geom_label(
    data = st_coordinates(province_label_sf) %>%
      as.data.frame() %>%
      bind_cols(province_label_sf %>% st_drop_geometry()),
    aes(x = X, y = Y, label = province_name),
    size = 2.5, fontface = "plain", color = "black", label.size = 0.2,
    label.padding = unit(0.2, "lines"), fill = "white", alpha = 0.8
  ) +

  # Add city nodes
  geom_sf(
    data = city_sf,
    aes(size = occurrence),
    shape = 21, fill = "#e41a1c", color = "white", alpha = 0.7, stroke = 0.3,
    show.legend = FALSE
  ) +

  # Add city labels
  geom_sf_text(
    data = city_sf_filtered,
    aes(label = paste0(city_en, "\n(", occurrence, ")")),
    nudge_y = 0.5, size = 2, fontface = "bold", color = "black", lineheight = 0.8,
    family = "sans"
  ) +

  # Add arrow city labels
  geom_sf_text(
    data = arrow_cities_sf,
    aes(label = paste0(city_en, "\n(", occurrence, ")")),
    size = 2, fontface = "bold", color = "black", lineheight = 0.8,
    family = "sans"
  ) +

  # Add arrows
  geom_segment(
    data = arrow_coords,
    aes(x = start_x, y = start_y, xend = city_x, yend = city_y),
    arrow = arrow(length = unit(0.12, "cm"), type = "closed", angle = 15),
    color = "black", linewidth = 0.3
  ) +

  # Set color scheme
  scale_fill_manual(
    name = "Number of Articles",
    values = c(
      "No Data" = "#ffffff",
      "1–19" = "#deebf7",
      "20–99" = "#9ecae1",
      "100–499" = "#4292c6",
      "500–999" = "#2171b5",
      ">=1000" = "#084594"
    ),
    drop = FALSE
  ) +

  # Configure city point size
  scale_size_continuous(range = c(2, 10), breaks = c(50, 100, 200, 500)) +

  # Add Northwestern province legend
  scale_linetype_manual(
    name = "",
    values = c("Northwest Provinces" = "solid"),
    guide = guide_legend(
      override.aes = list(color = "#FF7F00", size = 1.5, alpha = 0.8)
    )
  ) +

  # Finalize layout
  coord_sf(expand = FALSE) +
  theme_minimal() +
  theme(
    plot.background = element_rect(fill = "white", color = NA),
    panel.background = element_rect(fill = "white", color = NA),
    axis.text = element_blank(),
    axis.ticks = element_blank(),
    axis.title = element_blank(),
    panel.grid = element_blank(),
    legend.position = "right",
    legend.box = "vertical",
    plot.margin = margin(1, 1, 1, 1, "cm"),
    plot.title = element_text(size = 12, face = "bold", hjust = 0.5, margin = margin(0, 0, 10, 0)),
    legend.title = element_text(size = 8, face = "bold"),
    legend.text = element_text(size = 6),
    legend.key.size = unit(0.3, "cm"),
    legend.key.width = unit(0.3, "cm"),
    legend.key.height = unit(0.3, "cm"),
    legend.background = element_rect(fill = "white", color = NA),
    legend.margin = margin(3, 3, 3, 3),
    legend.spacing = unit(0.1, "cm"),
    legend.box.spacing = unit(0.1, "cm"),
    legend.box.margin = margin(0, 0, 10, 0)
  )
# Return plot
p
