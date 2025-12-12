# Findings {#sec-findings}

## Number and Substance of Topics

After data cleaning and preprocessing, we proceed with the STM analysis to uncover the latent topics in our corpus.
Even though the STM model is a powerful tool for analysing text data, it facilitates the exploration of texts in a semiautomated way,
which means it requires careful consideration and input from the researcher.
The first critical step is determining the optimal number of topics,
which is not something that can be defined arbitrarily.
One needs to assess what number of topics will match the data.
The optimal number of topics (parameter *K*) is dependent on various factors.
If *K* is very small, then the corpus will be divided into a few general semantic contexts,
whereas if *K* is very large, then the collection will be divided into numerous topics,
a few of which may overlap, such that topics may be difficult to interpret.
There is no one-size-fits-all or "right" answer for choosing the number of topics *K*
[@grimmer2013, p. 285-286; @schmiedel2019, p. 948];
interpretability is an important justification in practice
[@blei2012, p. 82-83].
A good topic structure should consist of understandable, meaningful, and distinct semantic clusters, with each topic being mutually exclusive.

Following the approach outlined in @roberts2019 and @weston2023,
we utilise an iterative procedure to first evaluate models with different numbers of topics ranging from 5 to 50, incrementing by 5 using the `searchK()` function.
Next, we inspect both the cross-validation likelihood and semantic coherence to decide how many latent topics are in our corpus.
The cross-validation likelihood reflects the fit of each solution in a hold-out sample whereas semantic coherence is a measure of how often words in a topic co-occur.
The semantic coherence score measures how often high-probability words within a topic co-occur together, while exclusivity captures how unique the words are to each topic.
The held-out likelihood indicates the model's predictive accuracy on unseen data
[@roberts2019].

@fig-searchk-diagnostics contains a depiction of each metric across the various solutions and, when considering both these criteria,
it suggests that the optimal number of topics falls between 20 and 30 topics.
The choice of the final models was a trade-off between the statistical results based on a high held-out likelihood and a low residuals dispersion,
while downplaying the coherence of topics (a high value for the interpretability of topics is usually easy to obtain).
We then refined our topic search to explore all solutions between 20 and 30 topics incrementing by 1 and again
visually inspected the cross-validation exclusivity and semantic coherence results of each topic.
Finally, we identified 26 topics as the optimal solution based on these multiple criteria to implement the STM model.

![Diagnostic Values by Number of Topics][image-1]{#fig-searchk-diagnostics}

::: {.content-visible when-format="docx"}
<br>
:::

Due to the stochastic nature of topic modelling algorithms, different random initialisations can produce varying results even with the same number of topics.
To ensure the stability and robustness of our findings, we employed the `selectModel()` function to run 20 different models with the 26 topics.
This function facilitates comparing models with different random initialisations and selecting the one with optimal semantic coherence and held-out likelihood metrics.
As shown in @fig-model-selection, the third model is selected based on its superior performance across these diagnostic metrics,
which indicates that this initialisation achieves a good balance between semantic coherence and exclusivity, with relatively consistent performance across multiple runs.

![Model Selection Diagnostics][image-2]{#fig-model-selection}

::: {.content-visible when-format="docx"}
<br>
:::

After selecting the optimal model, we examine the semantic content
of each topic through their most representative words.
For each topic, we present two word sets: highest probability words and FREX
(FRequency and EXclusivity) words.
The FREX metric combines information about word frequency within a topic and how exclusive words are to that topic,
as measured by the ratio of the frequency of the term within a topic to its frequency in the corpus as a whole
[@roberts2019, p. 13].
@tbl-stm-topics in Appendix presents the STM output with 26 topics,
in which each topic is labeled on the basis of the highest probability and the frequent and exclusive (FREX) words.

```{r}
library(stm)
library(flextable)

# Load the saved model selection results
load("stm/selectModel_results_20250102_105551.RData")

# Use the selected model
selectedModel <- storage$runout[[3]]

# Extract top words using different metrics (n=10 words per topic)
topWords <- labelTopics(selectedModel, n = 10)

# Define topic labels
topic_labels <- c(
  "Provincial Textile and Light Industry",
  "Transportation and Communication Infrastructure",
  "Urban Administration and Public Services",
  "Geography and Ethnicity of Xinjiang",
  "State Economic Planning and Industrial Development",
  "Railway Infrastructure Construction",
  "Anti-imperialism and National Liberation",
  "Geological Surveys and Minerals",
  "Land Cultivation and Agricultural Production",
  "Strategic Position and Characteristics of Northwest",
  "Heavy Industry Development Strategy",
  "Regional Development Challenges",
  "Pastoral and Forestry Cooperative Experiments",
  "Historical Northwest Borderlands",
  "Central Administration of Northwestern Frontiers",
  "Modern Educational System Building",
  "National Defence and Industrial Development",
  "Multi-sector Engagement in Development Surveys",
  "Strategic Surveys and Regional Contention",
  "Mountains and River Systems",
  "Regional Manufacturing Development",
  "State-led Northwestern Development Programs",
  "Water Conservancy and Irrigation",
  "Eurasian Geopolitical Relations",
  "National Economy and Trade",
  "Cultural Institutions and Activities"
)

# Create interleaved data frame
topics_table <- data.frame(
  "Number" = rep(1:26, each = 2),
  "Topic Labels" = rep(topic_labels, each = 2),
  "Word Type" = rep(c("Highest Probability", "FREX"), times = 26),
  "Top Words" = c(rbind(
    apply(topWords$prob[1:26,], 1, function(x) paste(x, collapse = ", ")),
    apply(topWords$frex[1:26,], 1, function(x) paste(x, collapse = ", "))
  )),
  check.names = FALSE  # Prevents R from converting spaces to dots
)

# Create and format flextable
ft <- flextable(topics_table) %>%
  merge_v(j = 1:2) %>%
  align(j = 1, align = "center") %>%
  align(j = 2:4, align = "left") %>%
  set_header_labels(
    "Number" = "No.",
    "Topic Labels" = "Topic Labels",
    "Word Type" = "",
    "Top Words" = "Top Words"
  ) %>%
  # Add styling
  fontsize(size = 10, part = "all") %>%
  bold(part = "header") %>%  # Bold headers
  padding(padding.top = 2, padding.bottom = 2, part = "all") %>%  # Reduce vertical spacing
  bg(bg = "#f7f7f7", part = "header") %>%  # Light gray header
  bg(i = seq(1, nrow(topics_table), 2), bg = "#FFFFFF") %>%  # White rows
  bg(i = seq(2, nrow(topics_table), 2), bg = "#F9F9F9") %>%  # Light gray rows
  border(border.top = fp_border_default(color = "#E5E5E5"),
         border.bottom = fp_border_default(color = "#E5E5E5"),
         part = "all") %>%
  # Set specific column widths
  width(j = 1, width = 0.5) %>%  # No. column
  width(j = 2, width = 2) %>%    # Topic Labels
  width(j = 3, width = 1.2) %>%  # Word Type
  width(j = 4, width = 4)        # Top Words

# Add custom properties for HTML output
if (knitr::is_html_output()) {
  ft <- ft %>%
    fontsize(size = 11, part = "all") %>%
    fontsize(size = 12, part = "header")
}
```

The STM successfully captures the nuanced complexity of the Northwest development discourse through its 26 distinct topics.
Each topic represents a significant strand in the intricate tapestry of public and political conversation during this formative period.
Broadly, the discourse encompasses several major thematic areas: infrastructure initiatives, resource exploitation, industrial and agricultural development, educational and cultural projects, national defence and administrative governance, and engagement with ethnic frontier populations.
These interconnected themes reflect how the Northwestern frontier was simultaneously conceptualised as an economic opportunity, a strategic military buffer, and a space for cultural integration within the nation-building efforts.

Topic prevalence is the proportion of a document that can be associated with a particular topic
[@roberts2014].
STM ascribes a topic prevalence score for every topic to each document.
Using topic prevalence, one can examine how frequently various topics appear in the entire corpus.
To gain an overview of topical prevalence in the entire corpus,
@fig-topic-proportions displays the expected proportion of each topic in the corpus.
Topics in the figure are ranked in a descending order, showing the proportion of each topic relative to the entire corpus.
The figure reveals that topics are not evenly distributed across the corpus.
The most prevalent topics are Strategic Surveys and Regional Contention (19), State-led Northwestern Development Programs (22), and Central Administration of Northwestern Frontiers (15).
These topics together represent the dominant discourse on administrative governance, strategic surveys, and state-directed development initiatives.
In contrast, the least prevalent topics include Geological Surveys and Minerals (8), Anti-Imperialism and National Liberation (7), and Regional Manufacturing Development (21).

```{r}
#| label: fig-topic-proportions
#| fig-cap: "Expected Topic Proportions in Northwest China's Development Discourse"
#| fig-width: 10
#| fig-height: 8
#| warning: false
#| message: false

# Calculate topic proportions
topic_props <- colMeans(selectedModel$theta)

# Create topic labels with prefix
topic_labels_with_prefix <- paste0("Topic ", 1:26, ": ", topic_labels)

# Create plot data
plot_data <- data.frame(
  topic = factor(1:26),
  proportion = topic_props,
  label = topic_labels_with_prefix
) %>%
  arrange(desc(proportion))

# Create publication-quality bar plot
ggplot(plot_data, aes(x = reorder(label, proportion), y = proportion)) +
  geom_bar(stat = "identity", fill = "#6BAED6", alpha = 0.8) +
  coord_flip() +
  theme_minimal() +
  labs(
    y = "Expected Topic Proportion"
  ) +
  theme(
    axis.text.y = element_text(size = 9),
    axis.text.x = element_text(size = 9),
    axis.title.x = element_text(size = 11),
    axis.title.y = element_blank(),
    panel.grid.major.y = element_blank(),
    panel.grid.minor = element_blank()
  )
```

## Correlations and Structure of Topics

Beyond individual topic identification, understanding how topics relate to one another reveals the underlying discursive architecture of Northwest development discourse.
STM enables explicit estimation of topic correlations by replacing the Dirichlet distribution in standard LDA with a logistic normal distribution, allowing topics to co-occur within documents
[@roberts2014].
This approach generates a network representation where topics function as nodes, connected when they frequently co-occur in the same documents.
Such correlation analysis illuminates the organisational structure of the corpus and identifies overarching themes that transcend individual topics.
@fig-topic-correlations presents the correlation structure among the 26 topics.

```{r}
#| label: fig-topic-correlations
#| fig-cap: "Visualisation of the Topic Correlations"
#| fig-width: 12
#| fig-height: 10

library(igraph)
# Set a random seed for reproducibility
set.seed(1228)

# Calculate topic correlations
mod.out.corr <- topicCorr(selectedModel, method = c("simple", "huge"),
                         cutoff = 0.05)

# Define more vibrant color groups
topic_groups <- c(
    rep("#4575B4", 5),    # Blue
    rep("#74C476", 5),    # Green
    rep("#FC8D59", 5),    # Orange
    rep("#FFEDA0", 5),    # Yellow
    rep("#969696", 6)     # Gray
)

# Calculate topic proportions for node sizing
topic_props <- colMeans(selectedModel$theta)
node_sizes <- 20 * (topic_props/max(topic_props)) + 5

# Add number prefix to topic labels
numbered_topic_labels <- sprintf("%d. %s", 1:26, topic_labels)

# Create the plot
plot(mod.out.corr,
     vlabels = numbered_topic_labels,
     vertex.size = node_sizes,
     vertex.label.cex = 0.5,  # Reduced label size
     vertex.color = adjustcolor(topic_groups, alpha=0.8),  # Added transparency
     edge.color = "gray30",
     vertex.label.dist = 0,  # Place labels on nodes
     edge.curved = 0.2,
     layout = layout_with_fr,  # Use Fruchterman-Reingold layout
     vertex.label.color = "black",
     vertex.label.family = "sans",
     vertex.frame.color = NA  # Remove node borders
)
```

::: {.content-visible when-format="docx"}
<br>
:::

The correlation network resolves into two dominant clusters with a small peripheral satellite.
A governance-industry core sits alongside an infrastructure-resources block;
link density is highest where planning and strategy concentrate, with security bridging the clusters,
while cultural-educational and survey reportage are present but marginal.

**State-centric hubs organise the field.**
The most connected nodes---State Economic Planning and Industrial Development (5),
Strategic Position and Characteristics of the Northwest (10),
and Central Administration of Northwestern Frontiers (15)---tie sectoral agendas together,
integrating transport (2, 6), water conservancy (23), heavy industry (11), and agriculture (9)
into shared conversations about territorial integration and national priorities.

**Security bridges governance and production.**
Anti-imperialism and National Liberation (7) and Eurasian Geopolitical Relations (24)
link the planning hubs to defence and heavy industry (17, 11),
indicating that security logics frequently trumped strictly economic rationales;
contemporaries perceived multifront threats from Japan in the east and the Soviet in the north and west
[@forbes1986, pp. 116-121].

**Infrastructure and resources are framed through planning rather than productivity.**
Transportation and Communication Infrastructure (2), Railway Infrastructure Construction (6),
and Water Conservancy and Irrigation (23) connect more tightly to cross-cutting problems and
planning---Regional Development Challenges (12) and State Economic Planning (5)---than
to downstream production nodes such as Land Cultivation and Agricultural Production (9) or Regional Manufacturing Development (21).
This configuration indicates that technical works were discussed less as narrow productivity fixes and more as instruments for territorial integration and state capacity.

**Cultural-educational and survey reporting are prevalent yet structurally peripheral.**
Modern Educational System Building (16) and Cultural Institutions and Activities (26)
sit at the rim of the network with only occasional ties to Regional Manufacturing Development (21),
while Strategic Surveys and Regional Contention (19) is frequent in the corpus but near the edge.
This pattern suggests that descriptive reportage circulated largely as self-contained material rather than as connective tissue to policy debates,
reinforcing the dominance of planning and security as the grammar of integration.

The correlation structure reveals a top-down discursive architecture in which planning and security provide the conceptual framework, infrastructure and resources supply the practical vocabulary, and cultural-educational work serves to link peripheral populations to central state objectives.
This hierarchical organisation demonstrates how Northwest development discourse consistently reframed technical projects as instruments of administrative reach and strategic depth, reflecting the Republican state's efforts to extend its authority over frontier territories through both material and discursive means.

## Temporal Dynamics of Topics

A central question for our study is how the Northwest development discourse changed over time.
The period 1911--1949 saw tumultuous shifts in China's political and social situation, which we would expect to leave an imprint on public discussions about the frontier.
To rigorously analyse temporal trends, we utilised STM's capability to include document dates as a covariate, allowing the model to estimate how the prevalence of each topic varied by year
[@roberts2016].
The estimation model is formulated as:

$$Prevalence_{ij} \sim \beta_0 + \beta_1 \times Date_i + \varepsilon_i$$

In this formulation, $i$ denotes the document index and $j$ represents the topic index.
$Prevalence_{ij}$ constitutes the matrix of topic prevalence values for each document derived from our topic modelling analysis.
$Date_i$ corresponds to the publication date of the $i$th document in our corpus.

The visualisation in @fig-temporal-dynamics illustrates the chronological evolution of all 26 topics, with vertical dashed lines marking four critical historical junctures: the establishment of the Xibei Jun (1919), the Manchurian Incident (1931), the outbreak of the Second Sino-Japanese War (1937), and Japan's surrender (1945).

```{r}
#| label: fig-temporal-dynamics
#| fig-cap: "Temporal Dynamics of Topics"
#| fig-width: 15
#| fig-height: 12

# Clean date variable
out$meta$date <- as.numeric(sub("^(\\d{4}).*$", "\\1", out$meta$date))

# Estimate effects with smoothing
prep_smooth <- estimateEffect(
    1:26 ~ s(date),
    selectedModel,
    meta = out$meta,
    uncertainty = "Global"
)

# Function to wrap sub-titles
wrap_text <- function(text, width = 30) {
    words <- strsplit(text, " ")[[1]]
    lines <- character(0)
    current_line <- words[1]

    for (word in words[-1]) {
        if (nchar(current_line) + nchar(word) + 1 <= width) {
            current_line <- paste(current_line, word)
        } else {
            lines <- c(lines, current_line)
            current_line <- word
        }
    }
    lines <- c(lines, current_line)
    paste(lines, collapse = "\n")
}

# Set up the plotting layout with more space between plots
par(mfrow = c(5, 6),
    mar = c(2, 2, 5, 1),
    oma = c(3, 3, 3, 0),
    mgp = c(2, 1, 0))

# Plot each topic separately
for(i in 1:26) {
    # Plot without confidence intervals
    plot(prep_smooth,
         covariate = "date",
         topics = i,
         model = selectedModel,
         method = "continuous",
         xlab = "",
         ylab = "",
         main = "",  # Remove default title
         ylim = c(0, 0.3),
         labeltype = "custom",
         custom.labels = "",
         printlegend = FALSE,  # Remove legend box
         ci.level = 0)        # Remove confidence intervals

    # Add vertical lines for historical events
    abline(v = 1919, col = "gray20", lty = 2)
    abline(v = 1931, col = "gray20", lty = 2)
    abline(v = 1937, col = "gray20", lty = 2)
    abline(v = 1945, col = "gray20", lty = 2)

    # Create wrapped title
    wrapped_title <- wrap_text(paste("Topic", i, "-", topic_labels[i]))

    # Add wrapped title with adjusted parameters
    title(main = wrapped_title,
          font.main = 1,     # Regular font instead of bold
          # cex.main = 0.8,    # Slightly larger font size
          line = 0.5)        # Reduced space between title and plot
}
```

::: {.content-visible when-format="docx"}
<br>
:::

The temporal analysis reveals several distinctive patterns.
First, discussions of Northwest development were already gaining momentum in the 1920s, largely driven by internal political dynamics.
The pronounced peaks in topics such as Land Cultivation and Agricultural Production (9), Central Administration of Northwestern Frontiers (15), and State-led Northwestern Development Programs (22) during the early to mid-1920s correspond to the consolidation of power by the warlord Feng Yuxiang and his Guominjun (Nationalist Army) in the region
[@sheridan1966, pp. 149-158].
Feng, whose name appears as a representative term in Topic 15, initiated numerous state-building and modernisation projects aimed at strengthening his territorial base.
The discourse from this period reflects these top-down efforts at administrative control and economic development, long before the Japanese threat became the primary national concern.

Second, the political landscape of the early 1930s was defined by multiple, overlapping crises that reshaped the discourse.
The 1931 Manchurian Incident undoubtedly amplified security-centred rhetoric.
However, the period was also marked by the aftermath of the Central Plains War (1930), which led to Feng Yuxiang's defeat and created a power vacuum in the Northwest.
The sharp peak in Strategic Surveys and Regional Contention (19) around this time reflects this new reality.
The representative terms for this topic include not only academic bodies but also the names of military figures like Sun Dianying and Fu Zuoyi, who moved into the region to establish their own spheres of influence.
Thus, the surge in "surveys" and "investigations" was not purely academic; it was deeply intertwined with the strategic assessments of new political-military actors vying for control.

Simultaneously, the geopolitical threat from the north remained a potent undercurrent.
The Russian Empire and later the Soviet Union's establishment of a proxy state in Outer Mongolia in the 1920s and its direct military intervention in Xinjiang in 1934 heightened anxieties about border security
[@cordier2016; @paine1996].
The sustained presence of Eurasian Geopolitical Relations (24), with terms like "Moscow" and "Siberia", and Anti-imperialism (7) throughout this period indicates that the "imperialist" threat was seen as multi-faceted, emanating from both the Soviet Union and Japan.

Third, the outbreak of the full-scale Second Sino-Japanese War in 1937 marked a dramatic inflection point, transforming the language of Northwest development from one of peacetime opportunity to one of wartime necessity.
As coastal regions fell to Japan, the discourse shifted decisively towards the interior.
For example, Heavy Industry Development Strategy (11) remains relatively low in prominence through the 1920s and early 1930s but surges after 1937, peaking in the early 1940s.
This spike aligns with the wartime effort to relocate industry to the interior.
Similarly, National Defense and Industrial Development (17) shows a two-step jump: an increase after 1931 and an even larger one after 1937.
The war crystallised the Northwest's role as a strategic rear base, a theme that came to dominate all other developmental concerns.

Fourth, the analysis also reveals interesting temporal relationships between related topics.
For instance, while State Economic Planning (5) shows increased prevalence around 1931, Provincial Textile and Light Industry (1) only gains significant attention after 1937, suggesting a shift from central planning to concrete industrial implementation.
The Strategic Surveys and Regional Contention (19) shows notable peaks around both 1931 and 1945, indicating how academic attention responded to national crises by intensifying research on the Northwest's strategic potential.
Particularly noteworthy is the temporal pattern of topics related to resource development.
Geological Surveys and Minerals (8) shows early attention in the 1920s that diminishes after 1931, while Water Conservancy and Irrigation (23) gains increased attention after 1937.
This shift suggests an evolution from basic resource surveying to more applied development projects as the Northwest's strategic importance grew.

Fifth, the overarching before-and-after effect of World War II on the discourse.
Before the mid-1930s, discussions of the Northwest often framed it as a land of future promise---emphasising surveys, initial infrastructure (like scouting rail routes), migration schemes for Han settlers, and so on.
After 1937, the tone shifts to one of immediate exigency: the Northwest must be developed *now* as part of the war effort---build factories, move universities and industries inland, secure grain and minerals for the front.
Our topic prevalence graphs quantitatively capture this comprehensive transformation of priorities.
Topics related to surveying and long-term planning either plateau or decline after 1937, while those tied to urgent utilisation and militarisation spike sharply.
By war's end in 1945, most development talk recedes significantly.
This drop-off likely reflects war weariness and the Nationalist government's waning capacity;
indeed, after 1945 China was immediately embroiled in civil war, and Northwest development was deprioritised amid more pressing national struggles.
The post-1945 decline in topic prevalence suggests that the idea of the Northwest as a top-tier national concern was somewhat a wartime product---once the external threat lessened, attention shifted away until the PRC would later revive frontier development under a different paradigm.

In sum, viewing the Republican-era Northwest discourse chronologically reveals that it was not a single, steady trajectory but a series of phases shaped by a complex interplay of internal power struggles,
long-term geopolitical pressures from the north, and the escalating crisis with Japan.
The elites and media of the time maintained a versatile narrative that could pivot as circumstances changed.
In the 1920s, the Northwest was an *autonomous frontier* to be consolidated and modernised;
by the early 1930s, it was a *contested frontier* in a multi-front crisis;
and by the 1940s, it had become a *strategic heartland* to be fortified and mobilised for national survival.
These findings demonstrate how discourse analysis can illuminate the reciprocal relationship between historical context and rhetoric: what was said (topics), and how much it was said (topic proportions over time), was deeply intertwined with Republican China's changing fortunes.

[image-1]:	stm/searchK_diagnostics_20241201_172348.jpg
[image-2]:	stm/selectModel_diagnostics_20250102_105551.jpg