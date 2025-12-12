-- Remove comma after "et al." in citations to align with the reference style of HSCC.
-- This filter fixes the common formatting issue where "et al.," appears instead of "et al."

-- Copyright: © 2025–Present The Author
-- License: MIT License

function Str(elem)
    -- Only apply the filter for non-PDF formats
    if FORMAT ~= "latex" and FORMAT ~= "pdf" then
        if elem.text then
            elem.text = elem.text:gsub("al%.,", "al.")
        end
    end
    return elem
end
