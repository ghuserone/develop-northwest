--[[
abstract-keywords – move an abstract section into document metadata and append keywords

This filter has two functionalities:
1. Moves abstract sections from document body into metadata
2. Appends keywords to the abstract (for non-HTML formats)

The keywords are only appended to the abstract for non-HTML formats (PDF, DOCX, etc.),
because HTML templates already display keywords in a separate block.

A pagebreak is automatically added after the abstract:
- If keywords exist: pagebreak is added after keywords
- If no keywords: pagebreak is added after abstract

Usage:
- Write `# Abstract` heading in your markdown or qmd document, and the content below will be extracted
- Define keywords in YAML metadata (in _quarto.yml or document front matter):
  keywords:
    - Keyword One
    - Keyword Two
    - Keyword Three

Modified from:
- abstract-section by Albert Krewinkel: https://github.com/pandoc/lua-filters
- append-keywords by Albert Krewinkel: https://stackoverflow.com/a/75046662/19418090

Copyright: © 2025–Present Albert Krewinkel, The Author
License: MIT – see LICENSE file for details
]]

local stringify = (require 'pandoc.utils').stringify

-- Configuration: set to false to disable pagebreak after keywords
local add_pagebreak = true

-- Configuration for section identifiers to extract
local section_identifiers = {
  abstract = true,
}
local collected = {}

--- The level of the highest heading that was seen so far. Abstracts
--- must be at or above this level to prevent nested sections from being
--- treated as metadata. Only top-level sections should become metadata.
local toplevel = 6

--- Extract abstract from a list of blocks.
local function abstract_from_blocklist(blocks)
  local body_blocks = {}
  local looking_at_section = false

  for _, block in ipairs(blocks) do
    if block.t == 'Header' and block.level <= toplevel then
      toplevel = block.level
      if section_identifiers[block.identifier] then
        looking_at_section = block.identifier
        collected[looking_at_section] = {}
      else
        looking_at_section = false
        body_blocks[#body_blocks + 1] = block
      end
    elseif looking_at_section then
      if block.t == 'HorizontalRule' then
        looking_at_section = false
      else
        local collect = collected[looking_at_section]
        collect[#collect + 1] = block
      end
    else
      body_blocks[#body_blocks + 1] = block
    end
  end

  return body_blocks
end

--- Append keywords to abstract and add pagebreak
--- Only appends keywords for non-HTML formats since HTML templates display keywords separately
--- Always adds pagebreak after abstract (with or without keywords) for non-HTML formats
local function append_keywords_to_abstract(meta, format)
  -- Skip processing for HTML formats (they have their own keyword display)
  if format == 'html' or format == 'html4' or format == 'html5' then
    return meta
  end

  if not meta.abstract then
    return meta
  end

  -- Helper function to create pagebreak
  local function create_pagebreak()
    if not add_pagebreak then
      return pandoc.Null()
    end
    local fmt = format:match '[^%+]*'
    if fmt == 'docx' then
      return pandoc.RawBlock('openxml', '<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
    elseif fmt == 'latex' then
      return pandoc.RawBlock('tex', '\\newpage{}')
    else
      return pandoc.Null()
    end
  end

  if meta.keywords and #meta.keywords > 0 then
    -- insert comma and space between keywords
    local keywords, sep = pandoc.Inlines {}, pandoc.Inlines ', '
    for i, kw in ipairs(meta.keywords) do
      keywords:extend(kw)
      if i ~= #meta.keywords then
        keywords:extend(sep)
      end
    end

    -- Append keywords paragraph and pagebreak to abstract
    local keywords_para = pandoc.Para({ pandoc.Strong 'Keywords: ' } .. keywords)
    meta.abstract = meta.abstract .. { keywords_para, create_pagebreak() }
  else
    -- No keywords: just add pagebreak after abstract
    meta.abstract = meta.abstract .. { create_pagebreak() }
  end

  return meta
end

--- Main Pandoc function
Pandoc = function(doc)
  local meta = doc.meta

  -- configure section identifiers
  section_identifiers_list =
      (doc.meta['abstract-section'] or {})['section-identifiers']
  if section_identifiers_list and #section_identifiers_list > 0 then
    section_identifiers = {}
    for i, ident in ipairs(section_identifiers_list) do
      section_identifiers[stringify(ident)] = true
    end
  end
  -- unset config in meta
  doc.meta['abstract-section'] = nil

  -- Extract abstract sections from document body
  local blocks = {}
  if PANDOC_VERSION >= { 2, 17 } then
    -- Walk all block lists by default
    blocks = doc.blocks:walk { Blocks = abstract_from_blocklist }
  elseif PANDOC_VERSION >= { 2, 9, 2 } then
    -- Do the same with pandoc versions that don't have walk methods but the
    -- `walk_block` function.
    blocks = pandoc.utils.walk_block(
      pandoc.Div(doc.blocks),
      { Blocks = abstract_from_blocklist }
    ).content
  else
    -- otherwise, just check the top-level block-list
    blocks = abstract_from_blocklist(doc.blocks)
  end

  -- Move collected sections to metadata
  for metakey in pairs(section_identifiers) do
    metakey = stringify(metakey)
    local abstract = collected[metakey]
    if not meta[metakey] and abstract and #abstract > 0 then
      meta[metakey] = pandoc.MetaBlocks(abstract)
    end
  end

  -- Append keywords to abstract (format-aware)
  meta = append_keywords_to_abstract(meta, FORMAT)

  -- unset config in meta
  doc.meta['abstract-section'] = nil

  return pandoc.Pandoc(blocks, meta)
end
