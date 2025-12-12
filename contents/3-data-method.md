# Data and Method {#sec-data-method}

```{r}
# Load required libraries
library(tidyverse)
library(RColorBrewer)

# 显示中文
library(showtext)
showtext_auto()
font_add('Songti', 'Songti.ttc')
```

## Data Collection

This study draws upon two comprehensive digital databases of historical Chinese newspapers and periodicals,
which provide primary source materials from late imperial and Republican China.
The first source is the *Quan Guo Bao Kan Suo Yin* (CNBKSY),[^1]
a vast digital repository maintained by the Shanghai Library.
CNBKSY encompasses over 50 million indexed entries drawn from more than 50,000 publications,
spanning from the late Qing dynasty through the contemporary period.
It is one of the most extensive digital archives of Chinese periodical literature available to researchers.
The second source is the *Shenbao* Full-Text Database,[^2]
developed by Get-Hong Communication Company in Taiwan.
This database contains digitised text of *Shenbao*, one of the most influential and long-running Chinese-language newspapers of the modern period (1872--1949).
The *Shenbao* newspaper was a key forum for public discourse in late imperial and Republican China,
making its archive an invaluable resource for historical research.

To extract relevant articles on the development of Northwest China during the Republican era (1911--1949),
we employed a systematic keyword search strategy across both databases.
@tbl-search-strategy presents our comprehensive search methodology.
The search strategy employed two types of queries: combinations of "Northwest" with six development-related terms, and one standalone mobilisation phrase "Go to the Northwest".
The selection of these specific terms was based on close reading of the historical literature and preliminary corpus analysis,
ensuring comprehensive capture of relevant discourse while maintaining specificity to the Northwest development theme.
For each search query, "Northwest" and the development term must both appear (linked with AND), and these different query combinations were then linked using Boolean OR operators to capture the full range of relevant discourse.
All searches were conducted across multiple metadata fields, including titles, subtitles, abstracts, and publication names.
For the *Shenbao* Database specifically, we enhanced precision by constraining the proximity of keyword pairs to within 10 Chinese characters,
which helped filter out incidental mentions not directly related to regional development.
Using Python-based web scraping scripts, we retrieved an initial corpus of 9,677 relevant entries (7,970 from CNBKSY and 1,707 from *Shenbao*).

| Search Terms                       | CNBKSY                  | *Shenbao*            |
| ---------------------------------- | ----------------------- | -------------------- |
| 西北 開發 (Northwest + Exploitation)   | No proximity constraint | Within 10 characters |
| 西北 發展 (Northwest + Development)    | No proximity constraint | Within 10 characters |
| 西北 建設 (Northwest + Construction)   | No proximity constraint | Within 10 characters |
| 西北 經營 (Northwest + Administration) | No proximity constraint | Within 10 characters |
| 西北 考察 (Northwest + Investigation)  | No proximity constraint | Within 10 characters |
| 西北 調查 (Northwest + Survey)         | No proximity constraint | Within 10 characters |
| 到西北去 (Go to the Northwest)         | Exact phrase match      | Exact phrase match   |
| Date Range                         | 1911--1949              | 1911--1949           |
| Total Results                      | 7,970                   | 1,707                |

: Search Strategy for CNBKSY and *Shenbao* Databases {#tbl-search-strategy}

::: {.content-visible when-format="docx"}
<br>
:::

These entries encompass a range of document types, including news articles, editorials, academic essays, translated works, government reports, and opinion pieces,
reflecting the wide-ranging discussion of Northwest development at the time.
We recognise that these databases, centred on CNBKSY periodicals (predominantly from eastern cities) and *Shenbao* (Shanghai-based), reflect coastal and urban elite perspectives rather than the entire spectrum of contemporary viewpoints.
Our findings therefore represent media framing of Northwest development from China's political and intellectual centres---what editors and journalists printed---rather than a comprehensive account of local experiences or government enactments.

While the *Shenbao* database provides full-text content (already processed and searchable), the CNBKSY entries are primarily page images (scanned PDFs) without machine-readable text.
To obtain usable text from CNBKSY, we implemented a custom OCR (Optical Character Recognition) pipeline using Google Gemini,
a state-of-the-art multimodal large language model, for text extraction
[@geminiteam2024].
This model has demonstrated exceptional accuracy in recognising traditional Chinese print,
outperforming conventional OCR solutions such as Adobe Acrobat, ABBYY FineReader, and Tesseract in recent evaluations
[@chow2024; @filimonov2025].
Additionally, Gemini's API access and relatively low cost made it feasible to apply at the large scale required by our corpus.

To optimise OCR accuracy, particularly for historical documents of varying quality, we implemented a robust three-stage processing pipeline.
First, we systematically excluded entries containing only images or inscriptions,
eliminated duplicate articles appearing across multiple publications, and conducted manual reviews to remove irrelevant content.
Second, we addressed the challenge of multi-column layouts in historical publications through a semi-automated approach.
We developed a script to automatically identify and separate individual columns into discrete PDF pages, followed by manual verification and correction of any segmentation errors prior to OCR processing.
Third, for a small subset of documents with severely degraded quality that remained illegible even after image enhancement,
we employed a hybrid human-machine approach as a last resort.
A research assistant would read these badly faded articles aloud in Mandarin Chinese, creating audio recordings that were then transcribed using OpenAI's Whisper speech-to-text technology
[@radford2022].
The resulting transcriptions were manually reviewed and corrected against the original documents to ensure accuracy.
This method was applied to only a limited number of documents where standard OCR proved inadequate, ensuring we did not exclude valuable historical content due to poor scan quality.
This multi-stage approach combining automated OCR, human-assisted transcription, and manual verification ensures high-quality text extraction while maintaining the integrity of the historical materials.

```{r}
#| label: count-data

# Read the CSV file
data <- read.csv("data/clean_data.csv")

# Count total articles
total_articles <- format(nrow(data), big.mark = ",")

# Count articles from Shenbao
shenbao_articles <- format(sum(data$tag == "Shenbao Full Text", na.rm = TRUE), big.mark = ",")

# Count articles from CNBKSY
cnbksy_articles <- format(nrow(data) - sum(data$tag == "Shenbao Full Text", na.rm = TRUE), big.mark = ",")

# Count articles that has full text from CNBKSY
cnbksy_fulltext <- format(sum(data$tag == "CNBKSY Full Text", na.rm = TRUE), big.mark = ",")

# Count journal and newspaper articles
journal_articles <- format(sum(data$type == "Journal", na.rm = TRUE), big.mark = ",")
newspaper_articles <- format(sum(data$type == "Newspaper", na.rm = TRUE), big.mark = ",")

# Calculate percentages with % symbol
journal_percentage <- paste0(round(as.numeric(gsub(",", "", journal_articles)) / as.numeric(gsub(",", "", total_articles)) * 100, 1), "%")
newspaper_percentage <- paste0(round(as.numeric(gsub(",", "", newspaper_articles)) / as.numeric(gsub(",", "", total_articles)) * 100, 1), "%")

# Count articles with full text from both CNBKSY and Shenbao
fulltext_articles <- format(sum(data$tag %in% c("CNBKSY Full Text", "Shenbao Full Text"), na.rm = TRUE), big.mark = ",")

# Calculate percentage
fulltext_percentage <- paste0(round(as.numeric(gsub(",", "", fulltext_articles)) / as.numeric(gsub(",", "", total_articles)) * 100, 1), "%")

# Count the number of characters in the corpus column
total_chars <- format(sum(nchar(data$corpus), na.rm = TRUE), big.mark = ",")
```

After completing these initial refinement steps and pre-processing the scanned PDFs, we excluded documents with severely compromised legibility.[^3]
This left us with `r cnbksy_fulltext` articles suitable for OCR processing.
For these remaining documents, we developed an automated pipeline utilising Python to interface with the Gemini API, employing carefully designed prompts to maximise text recognition accuracy while minimising potential errors.
While this approach enabled efficient text extraction, we remained mindful of potential hallucination artefacts inherent to large language models.
To maintain data quality, we implemented a rigorous post-processing protocol that included manual verification and correction of apparent errors.

A significant challenge in processing historical Chinese texts lies in the substantial evolution of character forms since the late nineteenth century
[@zhong2019; @weng2023].
These historical documents frequently employ variant characters (*yitizi* 異體字) that are rarely encountered in contemporary Chinese texts and may have multiple modern equivalents.
Given that contemporary NLP tools are predominantly trained on modern Chinese corpora, we standardised the text by converting variant
characters to their modern Simplified Chinese equivalents.
We then applied a Traditional-to-Simplified Chinese conversion process using the OpenCC framework[^4]
to ensure consistency across the corpus and eliminate potential ambiguity in character interpretation.
While this standardisation process necessarily involves some loss of historical linguistic nuance, it enables robust computational analysis while maintaining semantic fidelity to the source materials.

The resulting dataset comprises `r total_articles` articles, with `r cnbksy_articles` sourced from CNBKSY and `r shenbao_articles` from *Shenbao*.
Of this corpus, `r cnbksy_fulltext` articles contain complete text from CNBKSY, and `r shenbao_articles` articles include full text from *Shenbao*.
For articles where CNBKSY scans proved insufficiently legible for full-text extraction, we retained the entries for their significant contextual value and topical relevance,[^5]
utilising their titles and available abstracts as corpus representations.
The dataset demonstrates substantial coverage across publication types, with journal articles comprising `r journal_articles` entries (`r journal_percentage` of the total corpus) and newspaper articles accounting for `r newspaper_articles` entries (`r newspaper_percentage`).
Notably, `r fulltext_articles` articles (`r fulltext_percentage`) contain complete text from CNBKSY and *Shenbao*.
@fig-data-summary provides a detailed visualisation of the corpus distribution,
illustrating temporal patterns across sources and types,
while also mapping the distribution across the top 20 publications, publication locations, and authors.

```{r}
#| label: fig-data-summary
#| fig-cap: "Summary of Data Distribution, Top Publications, Places, and Authors"
#| fig-subcap:
#|   - 'Articles by Source, Type, and Year'
#|   - 'Top 20 Publications'
#|   - 'Top 20 Publication Places'
#|   - 'Top 20 Authors'
#| layout-ncol: 2
#| layout-nrow: 2

# Preprocess the data
data <- data %>%
  mutate(
    Source = ifelse(publication == "申报", "Shenbao", "CNBKSY"),
    Year = as.numeric(substr(date, 1, 4))
  )

# Combined plot for Source/Type and Year
combined_data <- data %>%
  mutate(
    Text_Status = case_when(
      tag == "Shenbao Full Text" ~ "Full Text (Shenbao)",
      tag == "CNBKSY Full Text" ~ "Full Text (CNBKSY)",
      TRUE ~ "Title/Abstract Only"
    )
  )

ggplot(combined_data, aes(x = Year)) +
  # First layer for Text Status
  geom_bar(aes(fill = Text_Status), position = "stack") +
  geom_line(aes(y = ..count.. * 2, color = type, group = type), 
            stat = "count", size = 0.6) +
  scale_fill_brewer(palette = "Set2", name = "Article Content") +
  scale_color_brewer(palette = "Set1", name = "Article Type") +
  scale_y_continuous(
    name = "Number of Articles (Content)",
    sec.axis = sec_axis(~./2, name = "Number of Articles (Type)")
  ) +
  labs(x = "Year") +
  theme_minimal() +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1),
    legend.position = "bottom",
    legend.box = "vertical",
    legend.margin = margin()
  ) +
  scale_x_continuous(breaks = seq(min(combined_data$Year, na.rm = TRUE), 
                                max(combined_data$Year, na.rm = TRUE), 
                                by = 5))

# Top 20 Publications Plot
top_publications <- data %>%
  count(publication, sort = TRUE) %>%
  top_n(20, n)

ggplot(top_publications, aes(x = reorder(publication, n), y = n)) +
  geom_bar(stat = "identity", fill = brewer.pal(8, "Blues")[5]) +
  coord_flip() +
  labs(x = "Publication", y = "Number of Articles") +
  theme_minimal() +
  theme(axis.text.y = element_text(size = 7))

# Top 20 Publication Places Plot
top_places <- data %>%
  mutate(places = strsplit(publication_place, ",")) %>%
  unnest(places) %>%
  filter(!is.na(places) & places != "" & places != "不详") %>%
  # Merge 北平 into 北京 as they represent the same city
  mutate(places = ifelse(places == "北平", "北京", places)) %>%
  count(places, sort = TRUE) %>%
  slice_max(n, n = 20, with_ties = FALSE)

ggplot(top_places, aes(x = reorder(places, n), y = n)) +
  geom_bar(stat = "identity", fill = brewer.pal(8, "Oranges")[5]) +
  coord_flip() +
  labs(x = "Publication Place", y = "Number of Articles") +
  theme_minimal() +
  theme(axis.text.y = element_text(size = 7))

# Top 20 Authors Plot
excluded_authors <- c("本报讯", "南京", "西安", "北平")
author_mappings <- c(
  "蒋委员长" = "蒋中正",
  "总裁" = "蒋中正",
  "咏霓" = "翁文灏",
  "戴传贤" = "戴季陶",
  "文萱" = "王文萱"
)

top_authors <- data %>%
  mutate(author = strsplit(author, " ")) %>%
  unnest(author) %>%
  mutate(author = ifelse(author %in% names(author_mappings), 
                        author_mappings[author], 
                        author)) %>%
  count(author, sort = TRUE) %>%
  filter(author != "" & !author %in% excluded_authors) %>%
  top_n(20, n)

ggplot(top_authors, aes(x = reorder(author, n), y = n)) +
  geom_bar(stat = "identity", fill = brewer.pal(8, "Greens")[5]) +
  coord_flip() +
  labs(x = "Author", y = "Number of Articles") +
  theme_minimal() +
  theme(axis.text.y = element_text(size = 7))
```

::: {.content-visible when-format="docx"}
<br>
:::

@fig-article-distribution-map illustrates the geographic distribution of articles on Northwest China's development by publication location.
The visualisation reveals a distinct spatial pattern with notable concentrations in eastern urban centres.
Shanghai and Nanjing emerge as the primary hubs of discourse, with each generating over 1,500 articles.
Other eastern metropolitan areas, including Beijing, Tianjin, and Guangzhou, maintained substantial yet comparatively modest publication outputs.
Chongqing gained prominence as a publication centre after 1937, following the Nationalist government's relocation during the Japanese invasion.
Within Northwest China itself, Xi'an (Shaanxi) and Lanzhou (Gansu) served as regionally significant publication sites owing to their strategic geographic locations.
This spatial distribution reflects the broader political economy of publishing in Republican China, where eastern cities housed the most established press institutions, even as wartime conditions forced shifts in these patterns.
The concentration of discourse in cities outside the Northwest region itself demonstrates that development initiatives were conceptualised as a national movement rather than merely a regional concern.

```{r}
#| label: fig-article-distribution-map
#| fig-cap: "Geographic distribution of articles on Northwest development by publication location. Circle size represents article frequency from each city over the 1911--1949 period. Base map showing 1926 provincial boundaries derived from @chgis2012; visualisation by the author."
#| fig-width: 10
#| fig-height: 8
#| dpi: 300
#| file: roc-map/article-distribution-map.r
```

## Data Cleaning

Text preprocessing for Chinese language presents unique challenges compared to English and other alphabetic languages.
While English text processing typically involves straightforward steps like case normalisation and removal of punctuation
[@tonidandel2022, p. 4],
Chinese text requires specialised tokenisation techniques due to its lack of explicit word boundaries.
This fundamental difference makes Chinese text preprocessing particularly challenging for natural language processing applications.

Word segmentation---the process of dividing Chinese text into meaningful word units---is a critical first step.
While several contemporary word segmentation tools exist, such as SnowNLP[^6] and THULAC[^7], their effectiveness on historical texts can be limited since they are primarily trained on modern Chinese corpora.
The ENPChina team's HistText tool
[@blouin2023],
specifically developed for "transitional Chinese" texts from the late 19th century to early 1950s, showed suboptimal performance in our experiments.
This limitation is particularly relevant given that, as shown in @fig-data-summary-1,
the majority of our corpus consists of texts from post-1930.
Despite being considered "transitional Chinese", these texts share substantial linguistic similarities with contemporary Chinese.
After extensive comparative testing, we found that Jieba[^8], when augmented with a custom dictionary tailored for Republican-era Chinese texts, provided optimal segmentation accuracy for our corpus.

Following word segmentation, we addressed the removal of stop words---high-frequency words that contribute minimal semantic value to the analysis.
While no universal stop word list exists, we employed a comprehensive approach by combining the established Harbin Institute of Technology (HIT) stop word dictionary with an additional dictionary specifically curated for Republican-era Chinese texts.
Furthermore, we enhanced the stop word list by including domain-specific terms that could potentially skew our analysis.
These terms, being our initial search keywords, appeared with high frequency in the corpus and their removal was necessary to reduce noise in the subsequent structural topic modelling analysis.
After completing the segmentation and stop word removal, our final corpus for STM analysis contained `r total_chars` characters.

## Research Method

In this study, we employ a text-as-data methodology
[@gentzkow2019; @benoit2020; @grimmer2022; @chiu2025]
to analyse the corpus of Republican-era newspaper and periodical writings on Northwest development.
Specifically, we utilise structural topic modelling (STM)
[@roberts2019],
an advanced form of topic modelling techniques, to conduct a comprehensive,
data-driven analysis of how contemporary press coverage reflected and shaped evolving narratives about Northwest China's development during this pivotal historical period.

Topic modelling, originally developed for document classification and information retrieval applications
[@blei2003],
has emerged as a powerful analytical tool in the humanities and social sciences for uncovering latent concepts and generating semantic theoretical insights
[@ying2022].
These computational methods excel at discovering hidden thematic structures within large-scale textual corpora and generating meaningful topical representations of documents.
The fundamental premise of topic modelling is that documents are composed of multiple topics in varying proportions, where each topic represents a probability distribution over words.
By analysing patterns of word co-occurrence across thousands of texts, topic models can identify coherent semantic themes without requiring pre-defined categories or manual annotation.
The robust capabilities of topic modelling have made these methods indispensable across multiple domains, including text mining, information retrieval, and social science research
[@tang2025].
Notably, topic modelling algorithms have demonstrated validity comparable to human coding
[@roberts2014],
while complementing traditional analytical approaches
[@nelson2021]
and reducing potential analytical biases
[@debnath2020].
These advantages make topic modelling particularly well-suited for examining historical discourse patterns across extensive newspaper and periodical collections.

We implement structural topic modelling (STM) using the stm package
[@roberts2019]
in R
[@rcoreteam2025]
for its distinctive methodological advantages aligned with our research objectives.
STM provides a probabilistic approach to text analysis by modelling topics as distributions over a fixed vocabulary,
where documents are represented as mixtures of these topics
[@roberts2016].
This methodology employs unsupervised machine learning algorithms to discover latent semantic structures within texts,
offering advantages over both traditional frequency-based methods and conventional topic modelling approaches.
Crucially, STM incorporates document-level metadata as covariates affecting topic prevalence
[@roberts2014],
allowing us to estimate how topic distributions vary with publication year, location, and source type within a single probabilistic framework.

Compared to alternative approaches, STM is particularly well-suited for our specific analytical objectives.
While newer transformer-based methods such as BERTopic
[@grootendorst2022]
offer promising capabilities and convenient visualisations,
they rely on pre-trained sentence embeddings that are tuned on contemporary web-era datasets and multilingual parallel corpora rather than Republican-era press.
High-quality Chinese and multilingual models exist, but domain mismatch and OCR noise in historical sources can degrade their downstream performance
[@todorov2022].
Moreover, BERTopic typically assesses temporal patterns through post-hoc grouping rather than jointly estimating multi-covariate effects on topic prevalence.
For historical Chinese corpora with OCR noise and orthographic variation,
STM's bag-of-words representation---paired with our cleaning and standardisation pipeline---provides a robust and interpretable foundation.
The robustness and versatility of STM have led to its widespread adoption across diverse academic disciplines,
including political science
[@xia2024; @lim2025],
environmental research
[@gavris2024; @mennig2025],
urban studies
[@cui2025; @morandell2025],
psychology
[@sakar2025; @abraham2024],
and tourism management
[@chen2025; @ramos-henriquez2025],
demonstrating its effectiveness in uncovering meaningful patterns in complex textual data.

[^1]:	CNBKSY: [https://www.cnbksy.com][1].

[^2]:	*Shenbao* Database: [https://tk.cepiec.com.cn/SP][2].

[^3]:	For certain articles that are extremely difficult to identify for the human eye, we try to find the full text from other sources, such as Hytung: [https://www.neohytung.com][3], another database of Chinese newspapers and periodicals, as well as published books which compiled articles from the Republican China era, such as @dongzhaoxiang1998.

[^4]:	Open Chinese Convert (OpenCC) is an open-source library for conversions between Traditional Chinese, Simplified Chinese and Japanese Kanji (Shinjitai): [https://github.com/BYVoid/OpenCC][4].

[^5]:	Structural topic modeling requires that no documents have completely missing text or metadata, which is one reason we chose not to remove CNBKSY entries lacking full text. We included those entries (often with titles or summaries) so that the dataset remained complete, though their influence on the model was minimized.

[^6]:	Snownlp: [https://github.com/isnowfy/snownlp][5].

[^7]:	THULAC: [http://thulac.thunlp.org][6].

[^8]:	Jieba: [https://github.com/fxsjy/jieba][7].

[1]:	https://www.cnbksy.com
[2]:	https://tk.cepiec.com.cn/SP
[3]:	https://www.neohytung.com
[4]:	https://github.com/BYVoid/OpenCC
[5]:	https://github.com/isnowfy/snownlp
[6]:	http://thulac.thunlp.org
[7]:	https://github.com/fxsjy/jieba