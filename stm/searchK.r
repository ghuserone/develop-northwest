# Load required package
library(stm)

# Configuration
# K_range <- seq(5, 50, by = 5)  # Find the optimal range of topics
K_range <- seq(20, 30, by = 1) # Refine the range to choose the optimal number of topics
n_cores <- 6 # Number of cores to use. My Mac mini has 8 cores, need to change this for other machines
seed_val <- 20241122 # Seed for reproducibility

# Create timestamp for file names
timestamp <- format(Sys.time(), "%Y%m%d_%H%M%S")

# Setup basic logging
log_file <- file.path(sprintf("searchK_log_%s.txt", timestamp))
sink(log_file, split = TRUE)

# Log start time and configuration
cat(sprintf("Analysis started at: %s\n", timestamp))
cat(sprintf("Testing topics from %d to %d\n", min(K_range), max(K_range)))
cat(sprintf("Using %d cores for computation\n", n_cores))

# Load and process data
data <- read.csv("../data/clean_data.csv")

# Process documents
cat("Processing documents...\n")
processed <- textProcessor(
  documents = data$corpus,
  metadata = data
)

# Prepare documents
# lower.thresh = 10 means terms appearing in fewer than 10 documents are removed
cat("Preparing documents...\n")
out <- prepDocuments(
  documents = processed$documents,
  vocab = processed$vocab,
  meta = processed$meta,
  lower.thresh = 10
)

# Run searchK analysis
cat("Running searchK analysis (this may take a while)...\n")
storage <- searchK(
  documents = out$documents,
  vocab = out$vocab,
  K = K_range,
  prevalence = ~ s(date) + publication + publication_place,
  data = out$meta,
  cores = n_cores,
  seed = seed_val
)

# Save results
cat("Saving results...\n")

# Save plot as high resolution jpeg
jpeg(sprintf("searchK_diagnostics_%s.jpg", timestamp),
  width = 3000, height = 2000, res = 300, quality = 100
)
plot(storage)
dev.off()

# Save complete results
save(storage, file = sprintf("searchK_results_%s.RData", timestamp))

# Close log
cat("Analysis complete.\n")
sink()
