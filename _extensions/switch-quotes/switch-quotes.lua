-- British to American English quotation style conversion, or vice versa

--- Copyright: © 2024–Present The Author
--- License: MIT License

-- Uncomment the following lines if you use British English quotation style
function Quoted(elem)
    -- Switch between single and double quotes
    if elem.quotetype == "SingleQuote" then
        elem.quotetype = "DoubleQuote"
    elseif elem.quotetype == "DoubleQuote" then
        elem.quotetype = "SingleQuote"
    end
    return elem
end

-- Handle placement of commas and periods according to American style
-- function Inlines(inlines)
--     local quote_end = nil
--     local last_in_quotation = false
--     local length = #inlines

--     for i = 1, length do
--         if inlines[i].t == "Quoted" then
--             quote_end = (i < length and inlines[i + 1].t == "Str") and inlines[i + 1].text:match("^[,.]") or nil
--             last_in_quotation = true
--         end

--         if last_in_quotation and quote_end and inlines[i].t == "Str" then
--             local punctuation = inlines[i].text:sub(1, 1)
--             if punctuation == "." or punctuation == "," then
--                 -- Move punctuation inside the quote
--                 local last_quote = inlines[i - 1]
--                 if last_quote.t == "Quoted" then
--                     table.insert(last_quote.content, pandoc.Str(punctuation))
--                     inlines[i] = pandoc.Str(inlines[i].text:sub(2))
--                 end
--                 quote_end = nil
--             end
--             last_in_quotation = false
--         end
--     end
--     return inlines
-- end
