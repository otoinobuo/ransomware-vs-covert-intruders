-- twocol.lua: body (Sections 1-7 and References) in two columns via multicol;
-- tables, figures and their captions/notes are set across the full page width.
local function raw(s) return pandoc.RawBlock('latex', s) end
local function is_table(b) return b ~= nil and b.t == 'Table' end
local function is_para(b) return b ~= nil and b.t == 'Para' end
local function starts_bold(b)
  return is_para(b) and b.content[1] ~= nil and b.content[1].t == 'Strong'
end
local function inline_latex(inlines)
  local s = pandoc.write(pandoc.Pandoc({pandoc.Plain(inlines)}), 'latex')
  return (s:gsub('%s+$', ''))
end

function Pandoc(doc)
  local bl = doc.blocks
  local n = #bl
  local kind = {}   -- 'cap', 'tab', 'note', 'fig'
  -- classify blocks around tables and figures
  for i = 1, n do
    local b = bl[i]
    if is_table(b) then
      kind[i] = 'tab'
      local p = bl[i-1]
      local captioned = false
      if is_para(p) and not kind[i-1] then
        local len = #pandoc.utils.stringify(p)
        if starts_bold(p) or len < 200 then kind[i-1] = 'cap'; captioned = true end
      elseif kind[i-1] == 'cap' then captioned = true end
      local nx = bl[i+1]
      if is_para(nx) and not is_table(bl[i+2]) and (captioned or (nx.content[1] and nx.content[1].t == 'Emph')) then
        kind[i+1] = 'note'
      end
    elseif b.t == 'Figure' then
      kind[i] = 'fig'
      if is_para(bl[i+1]) then kind[i+1] = 'note' end
    end
  end
  -- a short paragraph between two tables is the caption of the second
  for i = 1, n do
    if kind[i] == 'note' and is_table(bl[i+1]) then kind[i] = 'cap' end
  end

  -- move each caption paragraph into its table (longtable \caption), so that
  -- caption and first rows cannot be separated and no stray header is printed
  local skip = {}
  for i = 1, n do
    if kind[i] == 'tab' and kind[i-1] == 'cap' then
      bl[i].caption.long = pandoc.Blocks{ pandoc.Plain(bl[i-1].content) }
      skip[i-1] = true
    end
  end

  local out = {}
  local in_body, open, in_land = false, false, false
  local function openm()
    if in_body and not open and not in_land then
      out[#out+1] = raw('\\begin{multicols}{2}'); open = true
    end
  end
  local function closem()
    if open then out[#out+1] = raw('\\end{multicols}'); open = false end
  end

  for i = 1, n do
    local b = bl[i]
    if skip[i] then
      goto continue
    elseif b.t == 'Header' then
      local t = pandoc.utils.stringify(b)
      if b.level == 1 then
        closem()
        out[#out+1] = raw('\\begin{center}\\raggedright{\\Large\\bfseries ' .. inline_latex(b.content) .. '\\par}\\end{center}\\vspace{-0.5\\baselineskip}')
        goto continue
      end
      if b.level == 2 and t:match('^1%. Introduction') then in_body = true end
      if b.level == 2 and t:match('^Appendix A') then closem(); in_body = false end
      openm(); out[#out+1] = b
    elseif b.t == 'RawBlock' and b.text:match('^\\begin{landscape}') then
      closem(); in_land = true; out[#out+1] = b
    elseif b.t == 'RawBlock' and b.text:match('^\\end{landscape}') then
      out[#out+1] = b; in_land = false
    elseif in_land or not in_body then
      if kind[i] == 'note' and not in_land then out[#out+1] = raw('\\nopagebreak[4]') end
      out[#out+1] = b
    elseif kind[i] == 'tab' then
      closem()
      out[#out+1] = b
    elseif kind[i] == 'fig' then
      closem()
      local img = pandoc.utils.stringify(b.content[1].content[1].src or '')
      local src = b.content[1].content[1].src
      out[#out+1] = raw('\\Needspace{0.46\\textheight}')
      out[#out+1] = raw('\\begin{center}\\includegraphics[width=0.85\\linewidth,height=0.40\\textheight,keepaspectratio]{' .. src .. '}\\end{center}\\nopagebreak[4]')
    elseif kind[i] == 'note' then
      closem()
      out[#out+1] = raw('\\nopagebreak[4]')
      if bl[i-1] and bl[i-1].t == 'Figure' then
        out[#out+1] = b
      else
        out[#out+1] = raw('{\\small')
        out[#out+1] = b
        out[#out+1] = raw('}')
      end
    else
      openm(); out[#out+1] = b
    end
    ::continue::
  end
  closem()
  doc.blocks = out
  return doc
end
