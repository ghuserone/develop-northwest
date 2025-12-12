# Load required package
library(stm)

# Configuration
K_value <- 26 # Number of topics based on searchK results
seed_val <- 20241128 # Seed for reproducibility

# Create timestamp for file names
timestamp <- format(Sys.time(), "%Y%m%d_%H%M%S")

# Setup basic logging
log_file <- file.path(sprintf("selectModel_log_%s.txt", timestamp))
sink(log_file, split = TRUE)

# Log start time and configuration
cat(sprintf("Analysis started at: %s\n", timestamp))
cat(sprintf("Running model selection for K = %d\n", K_value))

# Load and process data
data <- read.csv("../data/clean_data.csv")

# Process documents
cat("Processing documents...\n")
processed <- textProcessor(
    documents = data$corpus,
    metadata = data
)

# Prepare documents
cat("Preparing documents...\n")
out <- prepDocuments(
    documents = processed$documents,
    vocab = processed$vocab,
    meta = processed$meta,
    lower.thresh = 10
)

# Run model selection
cat("Running model selection (this may take a while)...\n")
storage <- selectModel(
    documents = out$documents,
    vocab = out$vocab,
    K = K_value,
    prevalence = ~ date,
    max.em.its = 200,
    data = out$meta,
    runs = 20,
    seed = seed_val,
    gamma.prior = "L1"
)

# Save results
cat("Saving results...\n")

# Save plot as high resolution jpeg
jpeg(sprintf("selectModel_diagnostics_%s.jpg", timestamp),
    width = 3000, height = 2000, res = 300, quality = 100
)
plotModels(storage,
    pch = c(1, 2, 3, 4),
    legend.position = "bottomright")
dev.off()

# Save complete results
save(storage, out, file = sprintf("selectModel_results_%s.RData", timestamp))

# Log completion
cat("Analysis complete.\n")
sink()
