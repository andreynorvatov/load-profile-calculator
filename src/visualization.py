import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import Union, List, Tuple, Optional
from datetime import datetime


def set_style():
    """Устанавливает красивый стиль для графиков."""
    sns.set_theme(style="whitegrid")
    plt.rcParams['figure.figsize'] = (14, 10)
    plt.rcParams['font.size'] = 11
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10
    plt.rcParams['legend.fontsize'] = 10
    plt.rcParams['figure.titlesize'] = 16


def plot_operations(
    df_aggregated: pd.DataFrame,
    selected_days: Optional[List[Union[str, pd.Timestamp]]] = None,
    max_days_to_show: int = 10,
    figsize: Tuple[int, int] = (16, 12),
    title: str = "Анализ операций по часам",
    save_path: Optional[str] = None,
    show_plot: bool = True
) -> Tuple[plt.Figure, List[plt.Axes]]:
    """
    Строит комплексный график анализа операций на основе агрегированных данных.

    Args:
        df_aggregated: DataFrame, возвращаемый функцией aggregate_by_hour_and_day.
                       Индекс - часы (0-23), колонки - даты, 'Ср.знач', '90%'.
        selected_days: Список конкретных дней для отображения на линейном графике.
                       Если None, выбираются первые max_days_to_show дней.
        max_days_to_show: Максимальное количество дней для отображения, если selected_days не задан.
        figsize: Размер фигуры (ширина, высота) в дюймах.
        title: Заголовок всей фигуры.
        save_path: Путь для сохранения графика. Если None, график не сохраняется.
        show_plot: Показывать ли график (вызывает plt.show()).

    Returns:
        Кортеж (fig, axes) - объект фигуры и список осей.

    Raises:
        ValueError: Если DataFrame пустой или не содержит нужных колонок.
    """
    if df_aggregated.empty:
        raise ValueError("DataFrame пустой")

    if 'Ср.знач' not in df_aggregated.columns or '90%' not in df_aggregated.columns:
        raise ValueError("DataFrame должен содержать колонки 'Ср.знач' и '90%'")

    set_style()
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    fig.suptitle(title, fontsize=16, fontweight='bold', y=0.98)
    axes = axes.flatten()

    # 1. Линейный график операций по часам для отдельных дней
    ax1 = axes[0]

    # Выбираем колонки с датами (Timestamp)
    date_columns = [col for col in df_aggregated.columns if isinstance(col, pd.Timestamp)]

    if not date_columns:
        raise ValueError("В DataFrame не найдено колонок с датами (тип Timestamp)")

    # Определяем, какие дни показывать
    if selected_days is None:
        days_to_plot = date_columns[:max_days_to_show]
    else:
        # Преобразуем строки в Timestamp при необходимости
        days_to_plot = []
        for day in selected_days:
            if isinstance(day, str):
                try:
                    day_ts = pd.to_datetime(day)
                    if day_ts in date_columns:
                        days_to_plot.append(day_ts)
                except:
                    pass
            elif isinstance(day, pd.Timestamp) and day in date_columns:
                days_to_plot.append(day)
        if not days_to_plot:
            raise ValueError("Ни один из указанных дней не найден в DataFrame")

    # Цветовая палитра
    colors = sns.color_palette("husl", len(days_to_plot))

    for idx, day in enumerate(days_to_plot):
        values = df_aggregated[day].values
        ax1.plot(df_aggregated.index, values,
                marker='o', linewidth=2, markersize=6,
                label=day.strftime('%d.%m.%Y'), color=colors[idx])

    ax1.set_xlabel('Час дня')
    ax1.set_ylabel('Количество операций')
    ax1.set_title('Операции по часам (отдельные дни)')
    ax1.set_xticks(range(0, 24, 2))
    ax1.set_xlim(-0.5, 23.5)
    ax1.legend(title='Дата', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax1.grid(True, alpha=0.3)

    # 2. График среднего значения и 90-го перцентиля
    ax2 = axes[1]

    mean_values = df_aggregated['Ср.знач'].values
    p90_values = df_aggregated['90%'].values

    ax2.plot(df_aggregated.index, mean_values,
            marker='s', linewidth=3, markersize=7,
            label='Среднее (Ср.знач)', color='#2E86AB', zorder=3)
    ax2.plot(df_aggregated.index, p90_values,
            marker='^', linewidth=3, markersize=7,
            label='90-й перцентиль (90%)', color='#E63946', zorder=3)

    # Заполняем область между кривыми
    ax2.fill_between(df_aggregated.index, mean_values, p90_values,
                     alpha=0.2, color='#A8DADC', zorder=1)

    ax2.set_xlabel('Час дня')
    ax2.set_ylabel('Количество операций')
    ax2.set_title('Среднее значение и 90-й перцентиль')
    ax2.set_xticks(range(0, 24, 2))
    ax2.set_xlim(-0.5, 23.5)
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # 3. Heatmap распределения операций
    ax3 = axes[2]

    # Подготавливаем данные для heatmap (только дни, без статистик)
    heatmap_data = df_aggregated[date_columns].copy()
    heatmap_data = heatmap_data.T  # транспонируем: дни - строки, часы - колонки

    # Сортируем индексы (даты)
    heatmap_data = heatmap_data.sort_index()

    # Создаем heatmap
    sns.heatmap(heatmap_data,
                ax=ax3,
                cmap='YlOrRd',
                linewidths=0.5,
                linecolor='lightgray',
                cbar_kws={'label': 'Количество операций'})

    ax3.set_xlabel('Час дня')
    ax3.set_ylabel('Дата')
    ax3.set_title('Heatmap: распределение операций по часам и дням')
    ax3.set_xticks(range(0, 24, 2))
    ax3.set_xticklabels([str(int(h)) for h in range(0, 24, 2)])

    # 4. Боксплот распределения операций по часам
    ax4 = axes[3]

    # Собираем данные для боксплота: для каждого часа собираем значения по всем дням
    box_data = []
    positions = []
    for hour in df_aggregated.index:
        hour_values = df_aggregated.loc[hour, date_columns].values
        if len(hour_values) > 0:
            box_data.append(hour_values)
            positions.append(hour)

    bp = ax4.boxplot(box_data, positions=positions, patch_artist=True, widths=0.6)

    # Раскрашиваем боксплоты
    box_colors = sns.color_palette("Blues", len(box_data))
    for patch, color in zip(bp['boxes'], box_colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax4.set_xlabel('Час дня')
    ax4.set_ylabel('Количество операций')
    ax4.set_title('Распределение операций по часам (боксплот)')
    ax4.set_xticks(range(0, 24, 2))
    ax4.set_xlim(-0.5, 23.5)
    ax4.grid(True, alpha=0.3, axis='y')

    plt.tight_layout(rect=[0, 0, 1, 0.96])

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')

    if show_plot:
        plt.show()

    return fig, axes


def plot_single_day_comparison(
    df_aggregated: pd.DataFrame,
    day: Union[str, pd.Timestamp],
    figsize: Tuple[int, int] = (12, 6),
    title: Optional[str] = None,
    save_path: Optional[str] = None,
    show_plot: bool = True
) -> Tuple[plt.Figure, plt.Axes]:
    """
    Строит график операций для одного дня с наложением среднего и 90-го перцентиля.

    Args:
        df_aggregated: Агрегированный DataFrame.
        day: Конкретный день для отображения (строка 'YYYY-MM-DD' или Timestamp).
        figsize: Размер фигуры.
        title: Заголовок графика. Если None, генерируется автоматически.
        save_path: Путь для сохранения.
        show_plot: Показывать ли график.

    Returns:
        Кортеж (fig, ax).
    """
    if df_aggregated.empty:
        raise ValueError("DataFrame пустой")

    # Преобразуем day в Timestamp
    if isinstance(day, str):
        day_ts = pd.to_datetime(day)
    else:
        day_ts = day

    # Проверяем наличие дня в данных
    date_columns = [col for col in df_aggregated.columns if isinstance(col, pd.Timestamp)]
    if day_ts not in date_columns:
        raise ValueError(f"День {day_ts.date()} не найден в данных")

    set_style()
    fig, ax = plt.subplots(figsize=figsize)

    if title is None:
        title = f'Операции за {day_ts.strftime("%d.%m.%Y")}'
    fig.suptitle(title, fontsize=14, fontweight='bold')

    # Получаем данные за день
    day_values = df_aggregated[day_ts].values

    # Строим столбчатую диаграмму
    bars = ax.bar(df_aggregated.index, day_values,
                  color=sns.color_palette("viridis", len(df_aggregated.index)),
                  edgecolor='black', linewidth=1, alpha=0.8)

    # Добавляем среднее и 90-й перцентиль как горизонтальные линии
    mean_val = df_aggregated['Ср.знач'].mean()
    p90_val = df_aggregated['90%'].mean()

    ax.axhline(y=mean_val, color='#2E86AB', linestyle='--', linewidth=2,
               label=f'Среднее по всем дням: {mean_val:.1f}')
    ax.axhline(y=p90_val, color='#E63946', linestyle='--', linewidth=2,
               label=f'90-й перцентиль: {p90_val:.1f}')

    # Подписываем столбцы
    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                    f'{int(height)}', ha='center', va='bottom', fontsize=9)

    ax.set_xlabel('Час дня')
    ax.set_ylabel('Количество операций')
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlim(-0.5, 23.5)
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')

    if show_plot:
        plt.show()

    return fig, ax
