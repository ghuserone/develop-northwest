# Render DOCX, HTML and PDF at once
.PHONY: all
all: docx html pdf

# Target for generating and processing QMD files
.PHONY: dependencies
dependencies:
	@python _extensions/format-md.py

QUARTO := @quarto render index.qmd \
          -L _extensions/remove-et-al-comma.lua \
          -L _extensions/capitalize-subtitles.lua \
          --to

# Render DOCX
docx: dependencies
	$(QUARTO) $@

# Render HTML
html: dependencies
	$(QUARTO) $@

# Render PDF
pdf: dependencies
	$(QUARTO) $@

# Clean up auxiliary and generated files
.PHONY: clean
clean:
	@$(RM) -r .quarto .jupyter_cache *_cache *_files _freeze *_temp outputs
