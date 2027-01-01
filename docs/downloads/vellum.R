# vellum.R: the Vellum figure style for ggplot2. Generated from vellum.json; do not edit the hex values here.
# Usage:
#   source("vellum.R")
#   ggplot(d, aes(x, y, colour = series)) + geom_line(linewidth = vellum$lw) + scale_colour_vellum() + theme_vellum() +
#     labs(title = "The claim, in one sentence", subtitle = "unit line or settings", caption = "source and git stamp", y = NULL)
# Needs ggplot2 and scales. Fonts: Arial (or Helvetica, Liberation Sans); use ragg::agg_png or ggsave(device = ragg::agg_png) so the
# system fonts are found; for PDF use cairo_pdf.

vellum <- list(
  mode = "light",
  surface = "#FFFFFF", card = "#F7F5FA", grid = "#E9E6EE", rule = "#C6C1CE",
  muted = "#6F6A7A", secondary = "#4F4A59", ink = "#231F2B",
  names = c("coral", "jade", "violet", "amber", "leaf", "berry"),
  tone = c("#C6553A", "#00A6A0", "#663E9E", "#C98700", "#336700", "#CC5C8D"),
  fill = c("#F4957D", "#2AC3BC", "#CDB2FF", "#D19945", "#A8DC8C", "#E286AB"),
  tint = c("#FFDED5", "#C5F0ED", "#EAE0FF", "#F8E3C6", "#DAEED0", "#FFDBE8"),
  deep = c("#772C1A", "#005350", "#523779", "#624000", "#2B5409", "#73294B"),
  diverging = c("#8B3722", "#B14A31", "#D3694F", "#EC8E76", "#FAB8A8", "#E6E3EA", "#8BDCD6", "#2AC3BB", "#00A19B", "#00807B", "#00635F"),
  status = c(good = "#007835", warning = "#DAB327", serious = "#CA6719", critical = "#B02A2D"),
  title_font = "Arial", body_font = "Arial",
  lw = 0.72, thin = 0.28, band_alpha = 0.7,
  outline = 0.36
)
vellum$sequential <- list(
  coral = c("#FFE0D8", "#FAB8A8", "#EC8E76", "#D3694F", "#B14A31", "#8B3722", "#64281A"),
  jade = c("#CBF1EE", "#8BDCD6", "#2AC3BB", "#00A19B", "#00807B", "#00635F", "#004744"),
  violet = c("#EBE3FF", "#D2BFF8", "#B699EB", "#9A76D4", "#7C58B3", "#60438D", "#453065"),
  amber = c("#F8E5CB", "#EAC490", "#D79F4C", "#BB7E00", "#956300", "#734C00", "#543600"),
  leaf = c("#DDEED4", "#B4D7A2", "#89BC6D", "#659E41", "#48801F", "#356312", "#274710"),
  berry = c("#FFDDE9", "#F6B5CD", "#E68AAF", "#CC6490", "#AA4673", "#863359", "#60263F")
)

vellum_dark <- list(
  mode = "dark",
  surface = "#1F1C26", card = "#2A2633", grid = "#37323F", rule = "#524C5E",
  muted = "#A29CAC", secondary = "#C9C4D1", ink = "#EFECF4",
  names = c("coral", "jade", "violet", "amber", "leaf", "berry"),
  tone = c("#FF9B81", "#22D2CA", "#A584DC", "#C78B28", "#ABE48C", "#EA86AF"),
  fill = c("#E88A73", "#1DBCB5", "#9578C7", "#A97416", "#89BC6D", "#D2789D"),
  tint = c("#563229", "#104643", "#423656", "#4E3919", "#304426", "#54313F"),
  deep = c("#FFD7CC", "#B4EFEA", "#E6DAFF", "#F9DCB6", "#D1EBC3", "#FFD4E3"),
  diverging = c("#FAB8A8", "#EC8E76", "#D3694F", "#B14A31", "#8B3722", "#55505E", "#00635F", "#00807B", "#00A19B", "#2AC3BB", "#8BDCD6"),
  status = c(good = "#5FC27A", warning = "#DAB327", serious = "#F08A3C", critical = "#F06B6B"),
  title_font = "Arial", body_font = "Arial",
  lw = 0.72, thin = 0.28, band_alpha = 0.7,
  outline = 0.36
)
vellum_dark$sequential <- list(
  coral = c("#64281A", "#8B3722", "#B14A31", "#D3694F", "#EC8E76", "#FAB8A8", "#FFE0D8"),
  jade = c("#004744", "#00635F", "#00807B", "#00A19B", "#2AC3BB", "#8BDCD6", "#CBF1EE"),
  violet = c("#453065", "#60438D", "#7C58B3", "#9A76D4", "#B699EB", "#D2BFF8", "#EBE3FF"),
  amber = c("#543600", "#734C00", "#956300", "#BB7E00", "#D79F4C", "#EAC490", "#F8E5CB"),
  leaf = c("#274710", "#356312", "#48801F", "#659E41", "#89BC6D", "#B4D7A2", "#DDEED4"),
  berry = c("#60263F", "#863359", "#AA4673", "#CC6490", "#E68AAF", "#F6B5CD", "#FFDDE9")
)

# ggplot linewidth is in mm; the style's 1.6 pt line is 0.56 mm.

# Fonts. With ragg installed, ggsave(device = ragg::agg_png) finds the system fonts by name. Without it, on Windows, the base
# png() device needs the families registered once per session; vellum_fonts() does that and is safe to call anywhere.
vellum_fonts <- function(V = vellum) {
  if (.Platform$OS.type == "windows" && !requireNamespace("ragg", quietly = TRUE)) {
    grDevices::windowsFonts(); args <- list()
    args[[V$title_font]] <- grDevices::windowsFont(V$title_font)
    args[[V$body_font]] <- grDevices::windowsFont(V$body_font)
    do.call(grDevices::windowsFonts, args)
  }
  invisible(NULL)
}

theme_vellum <- function(base_size = 9, V = vellum) {
  ggplot2::theme_minimal(base_size = base_size, base_family = V$body_font) +
    ggplot2::theme(
      plot.background = ggplot2::element_rect(fill = V$surface, colour = NA),
      panel.background = ggplot2::element_rect(fill = V$surface, colour = NA),
      panel.grid.major.x = ggplot2::element_blank(),
      panel.grid.minor = ggplot2::element_blank(),
      panel.grid.major.y = ggplot2::element_line(colour = V$grid, linewidth = 0.25),
      axis.line.x = ggplot2::element_line(colour = V$grid, linewidth = 0.3),
      axis.ticks = ggplot2::element_blank(),
      axis.text = ggplot2::element_text(colour = V$muted, size = base_size - 1),
      axis.title = ggplot2::element_text(colour = V$muted, size = base_size),
      axis.title.y = ggplot2::element_blank(),   # the unit goes in the subtitle or a unit line
      plot.title = ggplot2::element_text(family = V$title_font, face = "bold", colour = V$ink, size = base_size + 2, hjust = 0),
      plot.subtitle = ggplot2::element_text(colour = V$muted, size = base_size, margin = ggplot2::margin(b = 10)),
      plot.caption = ggplot2::element_text(colour = V$muted, size = base_size - 2, hjust = 0),
      plot.title.position = "plot", plot.caption.position = "plot",
      strip.text = ggplot2::element_text(colour = V$ink, face = "bold", hjust = 0, size = base_size),
      legend.position = "none",   # direct labels instead; set legend.position in labs() when there are more than four series
      legend.title = ggplot2::element_blank(),
      legend.text = ggplot2::element_text(colour = V$ink),
      plot.margin = ggplot2::margin(12, 16, 10, 12)
    )
}

scale_colour_vellum <- function(V = vellum, ...) ggplot2::scale_colour_manual(values = V$tone, ...)
scale_fill_vellum   <- function(V = vellum, ...) ggplot2::scale_fill_manual(values = V$tint, ...)
scale_fill_vellum_fill <- function(V = vellum, ...) ggplot2::scale_fill_manual(values = V$fill, ...)
scale_colour_vellum_deep <- function(V = vellum, ...) ggplot2::scale_colour_manual(values = V$deep, ...)
scale_fill_vellum_tone <- function(V = vellum, ...) ggplot2::scale_fill_manual(values = V$tone, ...)
scale_colour_vellum_seq <- function(family = "jade", V = vellum, ...) ggplot2::scale_colour_gradientn(colours = c(V$surface, V$sequential[[family]]), ...)
scale_fill_vellum_seq   <- function(family = "jade", V = vellum, ...) ggplot2::scale_fill_gradientn(colours = c(V$surface, V$sequential[[family]]), ...)
scale_fill_vellum_div   <- function(V = vellum, ...) ggplot2::scale_fill_gradientn(colours = V$diverging, ...)
scale_colour_vellum_div <- function(V = vellum, ...) ggplot2::scale_colour_gradientn(colours = V$diverging, ...)

# An outlined point (shape 21): map the same variable to fill and colour, with scale_fill_vellum_fill() and
# scale_colour_vellum_deep().
geom_point_vellum <- function(mapping = NULL, data = NULL, size = 2, V = vellum, ...) {
  ggplot2::geom_point(mapping, data, size = size, shape = 21, stroke = V$outline, ...)
}

# Direct labels at the line ends (needs the last point per series; ggrepel is optional).
label_ends_vellum <- function(d, x, y, label, V = vellum, nudge = 0.01) {
  ggplot2::geom_text(data = d, ggplot2::aes(x = {{ x }}, y = {{ y }}, label = {{ label }}), hjust = 0, nudge_x = nudge,
                     colour = V$ink, family = V$body_font, size = 2.6)
}

# Gradients: multi-hue sequential scales, nine stops, lightness monotone. Use for magnitude only, never as a decoration.
vellum$gradients <- list(
  lagoon = c("#E6EEE1", "#B2E2B8", "#74D3A7", "#11C0A3", "#00A59E", "#0088A2", "#1F6A9F", "#424D7A", "#3F3B46"),
  ember = c("#F2EADD", "#F5CB9E", "#F2AA73", "#E9895A", "#D66C51", "#BB5550", "#994750", "#733E4B", "#46393E"),
  shore = c("#F3EADD", "#E7D29A", "#C7C068", "#9BB149", "#68A244", "#348E4B", "#007851", "#0F5E4F", "#31413F")
)
vellum_dark$gradients <- list(
  lagoon = c("#343A30", "#2A5633", "#006F4C", "#008570", "#009A94", "#00ADCD", "#72B8F3", "#B6C5F9", "#E0DBEA"),
  ember = c("#3D372C", "#654216", "#8B4B0A", "#AE5423", "#CC6349", "#E27871", "#EF939A", "#F3B3C1", "#EAD9DF"),
  shore = c("#3E372D", "#5A480F", "#676000", "#687C00", "#5F983A", "#5AB26C", "#68C79C", "#91D8C6", "#D0E3E1")
)
scale_fill_vellum_grad   <- function(name = "lagoon", V = vellum, ...) ggplot2::scale_fill_gradientn(colours = V$gradients[[name]], ...)
scale_colour_vellum_grad <- function(name = "lagoon", V = vellum, ...) ggplot2::scale_colour_gradientn(colours = V$gradients[[name]], ...)
