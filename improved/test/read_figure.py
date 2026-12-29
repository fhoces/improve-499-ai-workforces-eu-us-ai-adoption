"""Read the bars of Figure 3 (PDF page 12) by pixel scale.

Usage: python3 code/read_figure.py <report.pdf> <out.tsv>

Takes the one embedded raster image on PDF page 12, finds the horizontal grid lines at 0, 5, 10, 15, 20 and 25,
fits a line from pixel row to value, finds the 38 bars (19 sectors, firms dark, workers blue) and writes the value
of each bar top. The sector names are given in the left-to-right order of the drawing (they are labels of the image).
"""
import sys
import numpy as np
import fitz

SECTORS = ["Agriculture", "Arts and Entertainment", "Construction", "Other Services", "Mining",
           "Accom. and Food Services", "Wholesale trade", "Retail trade", "Transportation",
           "Administrative Services", "Utilities", "Educational services", "Manufacturing", "Heath Care",
           "Real Estate", "Finance", "Management", "Professional Services", "Information"]


def main(pdf, out):
    doc = fitz.open(pdf)
    page = doc[11]
    xref = page.get_images(full=True)[0][0]
    pix = fitz.Pixmap(doc, xref)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    dark = (r < 40) & (g < 60) & (b > 40) & (b < 110)        # firms, navy
    blue = (r < 40) & (g > 60) & (g < 130) & (b > 180)       # workers, blue
    gray = (abs(r - g) < 6) & (abs(g - b) < 6) & (r > 190) & (r < 250)
    # grid lines (0, 5, ..., 25): rows where light gray spans most of the plot width; centre weighted by darkness,
    # in continuous coordinates (pixel row y covers [y, y+1])
    plot_h = 500
    rows = [y for y in range(plot_h) if gray[y, 80:105].all()]  # margin left of the first bar
    groups, cur = [], [rows[0]]
    for y in rows[1:]:
        if y - cur[-1] <= 1:
            cur.append(y)
        else:
            groups.append(cur); cur = [y]
    groups.append(cur)
    centres = []
    for gr in groups:
        w = np.array([255 - r[y, 80:105].mean() for y in gr])
        centres.append(float(np.sum((np.array(gr) + 0.5) * w) / w.sum()))
    assert len(centres) == 6, centres
    ys = np.array(sorted(centres))
    vs = np.array([25, 20, 15, 10, 5, 0])
    slope, icept = np.polyfit(ys, vs, 1)
    resid = vs - (slope * ys + icept)

    def runs(mask):
        cols = np.where(mask[:plot_h].any(axis=0))[0]
        out, cur = [], [cols[0]]
        for c in cols[1:]:
            if c - cur[-1] <= 1:
                cur.append(c)
            else:
                out.append(cur); cur = [c]
        out.append(cur)
        return [x for x in out if len(x) > 5]
    rf, rw = runs(dark), runs(blue)
    assert len(rf) == 19 and len(rw) == 19, (len(rf), len(rw))

    def top(mask, cols, colour):
        # top edge: first full row of the bar, less the coverage of the anti-aliased row above it
        tops = []
        for c in cols[3:-3]:
            y = int(np.where(mask[:plot_h, c])[0].min())
            above = r[y - 1, c]
            cov = (255 - above) / (255 - colour)
            tops.append(y - min(max(cov, 0.0), 1.0))
        return float(np.median(tops))
    rows_out = []
    for s, cf, cw in zip(SECTORS, rf, rw):
        vf = slope * top(dark, cf, 1) + icept
        vw = slope * top(blue, cw, 5) + icept
        rows_out.append((s, vf, vw))
    y0 = ys[-1]
    with open(out, "w") as f:
        f.write(f"# pixels per unit {(-1/slope):.3f}; zero line row {y0:.2f}; grid fit max residual {abs(resid).max():.3f}\n")
        f.write("sector\tfirms_read\tworkers_read\n")
        for s, vf, vw in rows_out:
            f.write(f"{s}\t{vf:.2f}\t{vw:.2f}\n")
    print(open(out).read())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
