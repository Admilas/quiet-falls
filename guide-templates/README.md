# Guide templates — how to make a new guide

Three steps:

1. **Copy the `example` folder** and rename it for the spot (e.g. `falls-03-cedar-staircase`).
2. **Fill in `guide-info.txt`** in that folder — name, area, tags (type, difficulty,
   distance, season, swim, hammock), price copies, and the text sections: about, public directions,
   secret directions, challenges, bring list. Drop your photos in the same folder and put
   their filenames in `photo1:` / `photo2:` (strip GPS data from photos first).
3. **Build the PDF.** Either ask Muse ("build Falls No. 03 from this folder, classic
   style") or run it yourself:

   ```
   python3 build_guide.py falls-03-cedar-staircase --style classic --copy 1 --buyer buyer@email.com
   ```

   - `--style classic` = the narrative layout (cover photo, registration page, full text)
   - `--style field` = the compact field sheet (need-to-know box up front, checklists)
   - `--copy` and `--buyer` stamp that buyer's copy. Build one PDF per sale so every
     copy is registered and traceable.
   - The secret directions are rendered into the PDF as an image automatically, so they
     can't be copied or searched.

`template-a-classic.pdf` and `template-b-field-sheet.pdf` in this folder are the two
layouts filled with placeholder text, so you can see exactly what each one looks like
before choosing.
