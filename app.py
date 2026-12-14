
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import PercentFormatter
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from statistics import mean
from store import Store, level
from model import predict

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

BG = "#edf2f7"
NAVY = "#15334a"
TEAL = "#147d85"
WHITE = "#ffffff"
GRAY = "#64748b"
BORDER = "#dce5ed"

COLORS = {
    "Baja": "#16866b",
    "Media": "#b78317",
    "Alta": "#cf515b"
}


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.store = Store()

        self.title("SmartParking BI")
        self.geometry("1200x820")
        self.minsize(900, 650)
        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.source = tk.StringVar(
            value="Birmingham"
            if self.store.reference_samples()
            else "Local"
        )

        self.k = tk.StringVar(value="3")

        self.target = tk.StringVar(
            value=(
                datetime.now() + timedelta(hours=1)
            ).strftime("%Y-%m-%d %H:%M")
        )

        self.create_sidebar()

        self.body = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )

        self.body.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=18,
            pady=18
        )

        self.refresh()

    def create_sidebar(self):

        side = ctk.CTkFrame(
            self,
            fg_color=NAVY,
            corner_radius=0,
            width=220
        )

        side.grid(
            row=0,
            column=0,
            sticky="ns"
        )

        side.grid_propagate(False)

        ctk.CTkLabel(
            side,
            text="SmartParking",
            font=("Arial", 23, "bold"),
            text_color=WHITE
        ).pack(pady=(30, 0))

        ctk.CTkLabel(
            side,
            text="BUSINESS INTELLIGENCE",
            font=("Arial", 10),
            text_color="#a8c5d7"
        ).pack(pady=(2, 30))

        menu = [
            ("Dashboard", self.refresh),
            ("Registrar entrada", self.enter),
            ("Registrar salida", self.exit),
            ("Historial", self.history),
            ("Importar históricos", self.import_data),
            ("Configuración", self.settings)
        ]

        for title, command in menu:

            ctk.CTkButton(
                side,
                text=title,
                command=command,
                fg_color="#23526e",
                hover_color=TEAL,
                height=44,
                corner_radius=8,
                font=("Arial", 13)
            ).pack(
                fill="x",
                padx=14,
                pady=6
            )

        ctk.CTkLabel(
            side,
            text="SmartParking BI\nVersión 1.0",
            text_color="#a8c5d7",
            font=("Arial", 11)
        ).pack(
            side="bottom",
            pady=20
        )

    def clear(self):

        for widget in self.body.winfo_children():
            widget.destroy()

    def action(self, fn):

        try:
            fn()
            self.refresh()

        except Exception as e:

            messagebox.showerror(
                "Operación no realizada",
                str(e)
            )

    def enter(self):

        plate = simpledialog.askstring(
            "Registrar entrada",
            "Placa o identificador del vehículo:",
            parent=self
        )

        if plate is not None:

            def register():

                self.store.enter(plate)
                self.source.set("Local")

            self.action(register)

    def exit(self):

        plate = simpledialog.askstring(
            "Registrar salida",
            "Placa o identificador del vehículo:",
            parent=self
        )

        if plate is not None:

            def register():

                amount = self.store.exit(plate)

                self.source.set("Local")

                messagebox.showinfo(
                    "Salida registrada",
                    f"Importe total: ${amount:,.2f} MXN"
                )

            self.action(register)

    def import_data(self):

        path = filedialog.askopenfilename(
            title="Seleccionar archivo histórico",
            filetypes=[("CSV", "*.csv")]
        )

        if path:

            def load():

                count = self.store.import_birmingham(path)

                self.source.set("Birmingham")

                messagebox.showinfo(
                    "Importación completada",
                    f"{count:,} registros incorporados."
                )

            self.action(load)

    def settings(self):

        capacity = simpledialog.askinteger(
            "Configuración",
            "Capacidad del estacionamiento:",
            initialvalue=int(
                self.store.setting("capacity")
            ),
            parent=self
        )

        if capacity is None:
            return

        rate = simpledialog.askfloat(
            "Configuración",
            "Tarifa por hora MXN:",
            initialvalue=self.store.setting("rate"),
            parent=self
        )

        if rate is not None:

            self.action(
                lambda: self.store.configure(
                    capacity,
                    rate
                )
            )

    def history(self):

        self.clear()

        ctk.CTkLabel(
            self.body,
            text="Historial de vehículos",
            font=("Arial", 28, "bold"),
            text_color=NAVY
        ).pack(anchor="w", pady=(0, 5))

        ctk.CTkLabel(
            self.body,
            text="Consulta las operaciones registradas.",
            text_color=GRAY
        ).pack(anchor="w", pady=(0, 20))

        card = ctk.CTkFrame(
            self.body,
            fg_color=WHITE,
            corner_radius=14
        )

        card.pack(fill="both", expand=True)

        style = ttk.Style()

        style.configure(
            "Treeview",
            rowheight=34,
            font=("Arial", 12)
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 12, "bold")
        )

        tree = ttk.Treeview(
            card,
            columns=(
                "plate",
                "entry",
                "exit",
                "amount"
            ),
            show="headings",
            height=20
        )

        headings = [
            "Identificador",
            "Fecha de entrada",
            "Fecha de salida",
            "Importe MXN"
        ]

        for column, title in zip(
            tree["columns"],
            headings
        ):

            tree.heading(column, text=title)

            tree.column(
                column,
                width=170,
                anchor="center"
            )

        for plate, entry, exit_time, amount in self.store.rows():

            entry_text = datetime.fromisoformat(
                entry
            ).strftime("%d/%m/%Y %H:%M")

            exit_text = (
                datetime.fromisoformat(
                    exit_time
                ).strftime("%d/%m/%Y %H:%M")
                if exit_time else "Estacionado"
            )

            tree.insert(
                "",
                "end",
                values=(
                    plate,
                    entry_text,
                    exit_text,
                    f"${amount:,.2f}"
                )
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

    def metrics(self, items):

        frame = ctk.CTkFrame(
            self.body,
            fg_color="transparent"
        )

        frame.pack(fill="x", pady=10)

        for i, (name, value, color) in enumerate(items):

            frame.grid_columnconfigure(
                i,
                weight=1,
                uniform="metric"
            )

            card = ctk.CTkFrame(
                frame,
                fg_color=WHITE,
                corner_radius=14,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=i,
                sticky="nsew",
                padx=5
            )

            ctk.CTkLabel(
                card,
                text=name,
                text_color=GRAY,
                font=("Arial", 12)
            ).pack(pady=(16, 2))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Arial", 25, "bold"),
                text_color=color
            ).pack(pady=(0, 16))

    def chart_card(self, title, subtitle, height=3.4):

        card = ctk.CTkFrame(
            self.body,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        card.pack(fill="x", pady=12)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 20, "bold"),
            text_color=NAVY
        ).pack(
            anchor="w",
            padx=22,
            pady=(18, 2)
        )

        ctk.CTkLabel(
            card,
            text=subtitle,
            text_color=GRAY,
            wraplength=740,
            justify="left"
        ).pack(
            anchor="w",
            padx=22,
            pady=(0, 12)
        )

        figure = Figure(
            figsize=(8, height),
            dpi=100,
            facecolor=WHITE,
            layout="constrained"
        )

        axis = figure.add_subplot(111)

        canvas = FigureCanvasTkAgg(
            figure,
            master=card
        )

        canvas.get_tk_widget().pack(
            fill="x",
            padx=18,
            pady=(0, 18)
        )

        return axis, canvas

    def style_axis(self, axis):

        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

        axis.spines["left"].set_color(BORDER)
        axis.spines["bottom"].set_color(BORDER)

        axis.tick_params(
            colors=GRAY,
            labelsize=10
        )

        axis.grid(
            alpha=0.15
        )

        axis.set_axisbelow(True)

    def refresh(self):

        self.clear()

        rows = self.store.rows()

        active = self.store.active()

        cap = int(
            self.store.setting("capacity")
        )

        available = max(0, cap - active)

        reference = (
            self.source.get() == "Birmingham"
        )

        if reference:

            records = self.store.db.execute("""
                SELECT measured, occupied, capacity
                FROM birmingham
                ORDER BY measured
            """).fetchall()

            samples = [
                (
                    datetime.fromisoformat(t),
                    100 * n / c,
                    level(n, c)
                )
                for t, n, c in records
                if c > 0 and 0 <= n <= c
            ]

        else:

            samples = [
                (
                    t,
                    100 * n / cap,
                    label
                )
                for t, n, label in self.store.samples()
            ]

        ctk.CTkLabel(
            self.body,
            text="Panel de control",
            font=("Arial", 30, "bold"),
            text_color=NAVY
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.body,
            text=(
                "Gestión y análisis de ocupación · " +
                datetime.now().strftime(
                    "%d/%m/%Y %H:%M"
                )
            ),
            text_color=GRAY
        ).pack(anchor="w", pady=(0, 10))

        switch = ctk.CTkFrame(
            self.body,
            fg_color=WHITE,
            corner_radius=12
        )

        switch.pack(fill="x", pady=8)

        ctk.CTkLabel(
            switch,
            text="Fuente de información",
            font=("Arial", 13, "bold"),
            text_color=NAVY
        ).pack(
            side="left",
            padx=14,
            pady=14
        )

        ctk.CTkSegmentedButton(
            switch,
            values=["Local", "Birmingham"],
            variable=self.source,
            selected_color=TEAL,
            selected_hover_color="#10656c",
            command=lambda _: self.refresh()
        ).pack(
            side="left",
            padx=10,
            pady=10
        )

        if reference:

            self.metrics([
                (
                    "Registros históricos",
                    f"{len(samples):,}",
                    TEAL
                ),
                (
                    "Ocupación promedio",
                    f"{mean(s[1] for s in samples):.1f}%"
                    if samples else "—",
                    TEAL
                ),
                (
                    "Días registrados",
                    len({
                        s[0].date()
                        for s in samples
                    }),
                    TEAL
                )
            ])

            source_text = (
                "Birmingham · Registros históricos de 2016 "
                "· Estacionamiento BHMBCCMKT01"
            )

        else:

            self.metrics([
                (
                    "Ocupados",
                    active,
                    TEAL
                ),
                (
                    "Disponibles",
                    available,
                    TEAL
                ),
                (
                    "Ingresos",
                    f"${sum(r[3] for r in rows):,.2f}",
                    TEAL
                ),
                (
                    "Operaciones",
                    len(rows),
                    TEAL
                )
            ])

            source_text = (
                "Información operativa del estacionamiento local"
            )

        ctk.CTkLabel(
            self.body,
            text=source_text,
            text_color=GRAY
        ).pack(anchor="w", pady=5)

        controls = ctk.CTkFrame(
            self.body,
            fg_color=WHITE,
            corner_radius=12
        )

        controls.pack(fill="x", pady=10)

        ctk.CTkLabel(
            controls,
            text="Consultar ocupación",
            font=("Arial", 14, "bold"),
            text_color=NAVY
        ).pack(
            side="left",
            padx=12,
            pady=14
        )

        ctk.CTkEntry(
            controls,
            textvariable=self.target,
            width=155
        ).pack(
            side="left",
            padx=6
        )

        ctk.CTkButton(
            controls,
            text="Consultar",
            fg_color=TEAL,
            hover_color="#10656c",
            command=lambda: self.action(
                lambda: datetime.strptime(
                    self.target.get(),
                    "%Y-%m-%d %H:%M"
                )
            )
        ).pack(
            side="left",
            padx=8
        )

        result = None
        target = None

        try:

            target = datetime.strptime(
                self.target.get(),
                "%Y-%m-%d %H:%M"
            )

            result = predict(
                samples,
                target,
                int(self.k.get())
            )

        except ValueError:
            pass

        ctk.CTkLabel(
            self.body,
            text="Análisis predictivo",
            font=("Arial", 22, "bold"),
            text_color=NAVY
        ).pack(
            anchor="w",
            pady=(15, 0)
        )

        self.metrics([
            (
                "Registros analizados",
                f"{len(samples):,}",
                TEAL
            ),
            (
                "Exactitud histórica",
                f"{result[1]:.1%}"
                if result and result[1] is not None
                else "—",
                TEAL
            ),
            (
                "Ocupación estimada",
                result[0] if result else "—",
                COLORS.get(result[0], GRAY)
                if result else GRAY
            )
        ])

        if result:

            prediction_card = ctk.CTkFrame(
                self.body,
                fg_color=WHITE,
                corner_radius=12,
                border_width=1,
                border_color=BORDER
            )

            prediction_card.pack(
                fill="x",
                pady=8
            )

            description = {
                "Baja": (
                    "Se estima una ocupación inferior al 40%."
                ),
                "Media": (
                    "Se estima una ocupación entre el 40% y el 80%, sin incluir el 80%."
                ),
                "Alta": (
                    "Se estima una ocupación igual o superior al 80%."
                )
            }

            ctk.CTkLabel(
                prediction_card,
                text="Estimación de disponibilidad",
                text_color=NAVY,
                font=("Arial", 16, "bold")
            ).pack(
                anchor="w",
                padx=18,
                pady=(14, 2)
            )

            ctk.CTkLabel(
                prediction_card,
                text=description[result[0]],
                text_color=COLORS[result[0]],
                font=("Arial", 13)
            ).pack(
                anchor="w",
                padx=18,
                pady=(0, 8)
            )

            if reference:

                ctk.CTkLabel(
                    prediction_card,
                    text=(
                        "Estimación basada en patrones históricos "
                        "de Birmingham, no en el estacionamiento local."
                    ),
                    text_color=GRAY,
                    wraplength=720,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=18,
                    pady=(0, 14)
                )

        if reference:

            bar, bar_canvas = self.chart_card(
                "Ocupación promedio diaria",
                "Comportamiento durante los últimos siete días registrados."
            )

            grouped = defaultdict(list)

            for t, pct, label in samples:

                grouped[t.date()].append(pct)

            dates = sorted(grouped)[-7:]

            values = [
                mean(grouped[d])
                for d in dates
            ]

            bar.set_ylim(0, 110)

            bar.yaxis.set_major_formatter(
                PercentFormatter(100)
            )

            bar.set_ylabel("Ocupación promedio")

            pie, pie_canvas = self.chart_card(
                "Distribución de ocupación",
                "Participación de cada nivel de ocupación histórica."
            )

            counts = Counter(
                s[2] for s in samples
            )

            labels = [
                "Baja",
                "Media",
                "Alta"
            ]

            pie_values = [
                counts[label]
                for label in labels
            ]

            palette = [
                COLORS[label]
                for label in labels
            ]

            center = (
                f"{len(samples):,}\nRegistros"
            )

        else:

            bar, bar_canvas = self.chart_card(
                "Entradas por día",
                "Número de vehículos registrados durante los últimos siete días."
            )

            dates = [
                datetime.now().date() -
                timedelta(days=i)
                for i in range(6, -1, -1)
            ]

            counts = Counter(
                row[1][:10]
                for row in rows
            )

            values = [
                counts[d.isoformat()]
                for d in dates
            ]

            bar.set_ylim(
                0,
                max(
                    5,
                    max(values, default=0) * 1.25
                )
            )

            bar.set_ylabel("Vehículos")

            bar.yaxis.get_major_locator().set_params(
                integer=True
            )

            pie, pie_canvas = self.chart_card(
                "Disponibilidad de espacios",
                "Distribución actual del estacionamiento."
            )

            labels = [
                "Ocupados",
                "Disponibles"
            ]

            pie_values = [
                active,
                available
            ]

            palette = [
                TEAL,
                "#c8dbe5"
            ]

            center = (
                f"{active}/{cap}\nOcupados"
            )

        bars = bar.bar(
            [
                d.strftime("%d/%m")
                for d in dates
            ],
            values,
            color=TEAL,
            width=0.55,
            zorder=3
        )

        bar.bar_label(
            bars,
            labels=[
                f"{v:.1f}%"
                if reference
                else str(v)
                for v in values
            ],
            padding=4,
            fontsize=10,
            color=NAVY
        )

        self.style_axis(bar)

        if not dates:

            bar.text(
                0.5,
                0.5,
                "Sin información disponible",
                transform=bar.transAxes,
                ha="center",
                color=GRAY
            )

        if sum(pie_values) > 0:

            wedges, *_ = pie.pie(
                pie_values,
                colors=palette,
                startangle=90,
                autopct=lambda p: (
                    f"{p:.1f}%"
                    if p >= 1
                    else ""
                ),
                pctdistance=0.8,
                wedgeprops={
                    "width": 0.42,
                    "edgecolor": WHITE,
                    "linewidth": 2
                }
            )

            pie.text(
                0,
                0,
                center,
                ha="center",
                va="center",
                fontsize=19,
                fontweight="bold",
                color=NAVY
            )

            pie.legend(
                wedges,
                [
                    f"{label}: {n:,}"
                    for label, n in zip(
                        labels,
                        pie_values
                    )
                ],
                loc="center left",
                bbox_to_anchor=(1, 0.5),
                frameon=False
            )

        else:

            pie.text(
                0.5,
                0.5,
                "Sin información disponible",
                transform=pie.transAxes,
                ha="center",
                color=GRAY
            )

            pie.set_axis_off()

        scatter, scatter_canvas = self.chart_card(
            "Comportamiento histórico de ocupación",
            "Relación entre el horario y el porcentaje de espacios ocupados.",
            height=4.6
        )

        zones = [
            (0, 40, "Baja"),
            (40, 80, "Media"),
            (80, 100, "Alta")
        ]

        for low, high, label in zones:

            scatter.axhspan(
                low,
                high,
                color=COLORS[label],
                alpha=0.08,
                zorder=0
            )

        scatter.axhline(
            40,
            color=COLORS["Media"],
            linestyle="--",
            linewidth=0.8,
            alpha=0.5
        )

        scatter.axhline(
            80,
            color=COLORS["Alta"],
            linestyle="--",
            linewidth=0.8,
            alpha=0.5
        )

        def hour(t):

            return (
                t.hour +
                t.minute / 60 +
                t.second / 3600
            )

        display = samples.copy()

        if not reference and rows:

            display.append((
                datetime.now(),
                100 * active / cap,
                level(active, cap)
            ))

        for label, color in COLORS.items():

            points = [
                s for s in display
                if s[2] == label
            ]

            step = max(
                1,
                (len(points) + 249) // 250
            )

            shown = points[::step]

            if shown:

                scatter.scatter(
                    [
                        hour(s[0])
                        for s in shown
                    ],
                    [
                        s[1]
                        for s in shown
                    ],
                    color=color,
                    label=label,
                    s=24,
                    alpha=0.5,
                    edgecolors="none",
                    zorder=3
                )

        hours = [
            hour(s[0])
            for s in display
        ]

        if target and result:

            target_hour = hour(target)

            hours.append(target_hour)

            scatter.axvline(
                target_hour,
                color=NAVY,
                linestyle="--",
                linewidth=1.5,
                label="Horario consultado"
            )

            scatter.scatter(
                [
                    hour(s[0])
                    for s in result[2]
                ],
                [
                    s[1]
                    for s in result[2]
                ],
                facecolors="none",
                edgecolors=NAVY,
                linewidths=2,
                s=110,
                label="Registros similares",
                zorder=5
            )

        if reference and hours:

            low_hour = max(
                0,
                int(min(hours)) - 1
            )

            high_hour = min(
                24,
                int(max(hours)) + 2
            )

        else:

            low_hour = 0
            high_hour = 24

        scatter.set_xlim(
            low_hour,
            high_hour
        )

        scatter.set_ylim(0, 100)

        ticks = list(
            range(
                low_hour,
                high_hour + 1,
                2
            )
        )

        scatter.set_xticks(ticks)

        scatter.set_xticklabels([
            f"{h:02d}:00"
            for h in ticks
        ])

        scatter.set_yticks([
            0, 20, 40, 60, 80, 100
        ])

        scatter.yaxis.set_major_formatter(
            PercentFormatter(100)
        )

        scatter.set_xlabel(
            "Hora del día",
            color=NAVY
        )

        scatter.set_ylabel(
            "Porcentaje de ocupación",
            color=NAVY
        )

        self.style_axis(scatter)

        handles, legend_labels = (
            scatter.get_legend_handles_labels()
        )

        if handles:

            scatter.legend(
                handles,
                legend_labels,
                loc="upper left",
                fontsize=9,
                frameon=True,
                facecolor=WHITE
            )

        if not display:

            scatter.text(
                0.5,
                0.5,
                "Sin registros históricos",
                transform=scatter.transAxes,
                ha="center",
                color=GRAY,
                fontsize=12
            )

        legend = ctk.CTkFrame(
            self.body,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )

        legend.pack(
            fill="x",
            pady=8
        )

        ctk.CTkLabel(
            legend,
            text="Niveles de ocupación",
            font=("Arial", 16, "bold"),
            text_color=NAVY
        ).pack(
            anchor="w",
            padx=18,
            pady=(14, 5)
        )

        levels = [
            ("Baja · Menor al 40%", COLORS["Baja"]),
            ("Media · 40% a menos del 80%", COLORS["Media"]),
            ("Alta · 80% a 100%", COLORS["Alta"])
        ]

        for text, color in levels:

            ctk.CTkLabel(
                legend,
                text="● " + text,
                text_color=color,
                font=("Arial", 13)
            ).pack(
                anchor="w",
                padx=18,
                pady=4
            )

        ctk.CTkLabel(
            legend,
            text="",
            height=5
        ).pack()

        bar_canvas.draw()
        pie_canvas.draw()
        scatter_canvas.draw()

        ctk.CTkLabel(
            self.body,
            text=(
                "SmartParking BI · Fuente histórica: UCI Parking Birmingham"
                if reference
                else "SmartParking BI · Información operativa local"
            ),
            text_color=GRAY,
            font=("Arial", 11)
        ).pack(pady=14)


if __name__ == "__main__":
    App().mainloop()
