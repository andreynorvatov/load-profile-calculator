import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import Union, List, Tuple, Optional
import plotly.express as px


def plot_operations_interactive(
    df_aggregated: pd.DataFrame,
    selected_days: Optional[List[Union[str, pd.Timestamp]]] = None,
    max_days_to_show: int = 10,
    title: str = "Анализ операций по часам",
    save_path: Optional[str] = None
) -> go.Figure:
    """
    Строит интерактивный комплексный график анализа операций на основе агрегированных данных.

    Args:
        df_aggregated: DataFrame, возвращаемый функцией aggregate_by_hour_and_day.
                       Индекс - часы (0-23), колонки - даты, 'Ср.знач', '90%'.
        selected_days: Список конкретных дней для отображения на линейном графике.
                       Если None, выбираются первые max_days_to_show дней.
        max_days_to_show: Максимальное количество дней для отображения, если selected_days не задан.
        title: Заголовок всей фигуры.
        save_path: Путь для сохранения интерактивного графика (HTML). Если None, график не сохраняется.

    Returns:
        Объект Figure из Plotly.

    Raises:
        ValueError: Если DataFrame пустой или не содержит нужных колонок.
    """
    if df_aggregated.empty:
        raise ValueError("DataFrame пустой")

    if 'Ср.знач' not in df_aggregated.columns or '90%' not in df_aggregated.columns:
        raise ValueError("DataFrame должен содержать колонки 'Ср.знач' и '90%'")

    # Создаем subplot с 4 графиками (2x2)
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Операции по часам (отдельные дни)',
            'Среднее значение и 90-й перцентиль',
            'Heatmap: распределение операций по часам и дням',
            'Распределение операций по часам (боксплот)'
        ),
        vertical_spacing=0.12,
        horizontal_spacing=0.15
    )

    # Выбираем колонки с датами (Timestamp)
    date_columns = [col for col in df_aggregated.columns if isinstance(col, pd.Timestamp)]

    if not date_columns:
        raise ValueError("В DataFrame не найдено колонок с датами (тип Timestamp)")

    # Определяем, какие дни показывать
    if selected_days is None:
        days_to_plot = date_columns[:max_days_to_show]
    else:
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

    # Цветовая палитра для дней
    colors = px.colors.qualitative.Set3[:len(days_to_plot)]

    # 1. Линейный график операций по часам для отдельных дней
    for idx, day in enumerate(days_to_plot):
        values = df_aggregated[day].values
        fig.add_trace(
            go.Scatter(
                x=df_aggregated.index,
                y=values,
                mode='lines+markers',
                name=day.strftime('%d.%m.%Y'),
                line=dict(color=colors[idx % len(colors)], width=2),
                marker=dict(size=6),
                hovertemplate=(
                    f'Дата: {day.strftime("%d.%m.%Y")}<br>' +
                    'Час: %{x}<br>' +
                    'Операций: %{y}<extra></extra>'
                )
            ),
            row=1, col=1
        )

    fig.update_xaxes(title_text="Час дня", row=1, col=1, tickmode='array', tickvals=list(range(0, 24, 2)))
    fig.update_yaxes(title_text="Количество операций", row=1, col=1)

    # 2. График среднего значения и 90-го перцентиля
    mean_values = df_aggregated['Ср.знач'].values
    p90_values = df_aggregated['90%'].values

    fig.add_trace(
        go.Scatter(
            x=df_aggregated.index,
            y=mean_values,
            mode='lines+markers',
            name='Среднее (Ср.знач)',
            line=dict(color='#2E86AB', width=3),
            marker=dict(size=7, symbol='square'),
            hovertemplate=(
                'Час: %{x}<br>' +
                'Среднее: %{y:.1f}<extra></extra>'
            )
        ),
        row=1, col=2
    )

    fig.add_trace(
        go.Scatter(
            x=df_aggregated.index,
            y=p90_values,
            mode='lines+markers',
            name='90-й перцентиль (90%)',
            line=dict(color='#E63946', width=3),
            marker=dict(size=7, symbol='triangle-up'),
            hovertemplate=(
                'Час: %{x}<br>' +
                '90-й перцентиль: %{y:.1f}<extra></extra>'
            )
        ),
        row=1, col=2
    )

    # Добавляем закрашенную область между кривыми
    fig.add_trace(
        go.Scatter(
            x=list(df_aggregated.index) + list(df_aggregated.index[::-1]),
            y=list(mean_values) + list(p90_values[::-1]),
            fill='toself',
            fillcolor='rgba(168, 218, 220, 0.3)',
            line=dict(color='rgba(255,255,255,0)'),
            name='Диапазон (среднее-90%)',
            showlegend=True,
            hoverinfo='skip'
        ),
        row=1, col=2
    )

    fig.update_xaxes(title_text="Час дня", row=1, col=2, tickmode='array', tickvals=list(range(0, 24, 2)))
    fig.update_yaxes(title_text="Количество операций", row=1, col=2)

    # 3. Heatmap распределения операций
    heatmap_data = df_aggregated[date_columns].copy()
    heatmap_data = heatmap_data.T  # транспонируем: дни - строки, часы - колонки
    heatmap_data = heatmap_data.sort_index()

    fig.add_trace(
        go.Heatmap(
            z=heatmap_data.values,
            x=[str(int(h)) for h in heatmap_data.columns],
            y=[d.strftime('%d.%m.%Y') for d in heatmap_data.index],
            colorscale='YlOrRd',
            colorbar=dict(title='Кол-во операций', len=0.4, y=0.2, x=1.02),
            hovertemplate=(
                'Дата: %{y}<br>' +
                'Час: %{x}<br>' +
                'Операций: %{z}<extra></extra>'
            )
        ),
        row=2, col=1
    )

    fig.update_xaxes(title_text="Час дня", row=2, col=1)
    fig.update_yaxes(title_text="Дата", row=2, col=1)

    # 4. Боксплот распределения операций по часам
    box_data = []
    positions = []
    for hour in df_aggregated.index:
        hour_values = df_aggregated.loc[hour, date_columns].values
        if len(hour_values) > 0:
            box_data.append(hour_values)
            positions.append(hour)

    fig.add_trace(
        go.Box(
            x0=None,  # будет задаваться через y
            y=box_data,
            name='Распределение',
            marker_color='lightblue',
            boxmean='sd',
            hovertemplate=(
                'Час: %{x}<br>' +
                'Медиана: %{median}<br>' +
                'Q1: %{q1}<br>' +
                'Q3: %{q3}<br>' +
                'Min: %{lowerfence}<br>' +
                'Max: %{upperfence}<extra></extra>'
            )
        ),
        row=2, col=2
    )

    # Для boxplot в plotly нужно задать позиции через x
    # Пересоздадим boxplot с правильными позициями
    fig.data = fig.data[:3]  # удаляем последний boxplot
    for idx, (hour, values) in enumerate(zip(positions, box_data)):
        fig.add_trace(
            go.Box(
                y=values,
                name=str(hour),
                boxmean='sd',
                marker_color=px.colors.sequential.Blues[int(5 + idx * 256 // len(positions)) % len(px.colors.sequential.Blues)],
                showlegend=False,
                hovertemplate=(
                    f'Час: {hour}<br>' +
                    'Медиана: %{median}<br>' +
                    'Q1: %{q1}<br>' +
                    'Q3: %{q3}<br>' +
                    'Min: %{lowerfence}<br>' +
                    'Max: %{upperfence}<extra></extra>'
                )
            ),
            row=2, col=2
        )

    fig.update_xaxes(title_text="Час дня", row=2, col=2, tickmode='array', tickvals=list(range(0, 24, 2)))
    fig.update_yaxes(title_text="Количество операций", row=2, col=2)

    # Обновляем layout
    fig.update_layout(
        title=dict(
            text=title,
            x=0.5,
            font=dict(size=20, color='black', family='Arial')
        ),
        height=800,
        width=1400,
        showlegend=True,
        template='plotly_white',
        hovermode='x unified'
    )

    fig.update_annotations(font_size=12)

    if save_path:
        fig.write_html(save_path, include_plotlyjs='cdn')

    return fig


def plot_single_day_comparison_interactive(
    df_aggregated: pd.DataFrame,
    day: Union[str, pd.Timestamp],
    title: Optional[str] = None,
    save_path: Optional[str] = None
) -> go.Figure:
    """
    Строит интерактивный график операций для одного дня с наложением среднего и 90-го перцентиля.

    Args:
        df_aggregated: Агрегированный DataFrame.
        day: Конкретный день для отображения (строка 'YYYY-MM-DD' или Timestamp).
        title: Заголовок графика. Если None, генерируется автоматически.
        save_path: Путь для сохранения (HTML). Если None, график не сохраняется.

    Returns:
        Объект Figure из Plotly.

    Raises:
        ValueError: Если DataFrame пустой или день не найден.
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

    # Создаем фигуру
    fig = go.Figure()

    if title is None:
        title = f'Операции за {day_ts.strftime("%d.%m.%Y")}'

    # Получаем данные за день
    day_values = df_aggregated[day_ts].values

    # Столбчатая диаграмма
    colors = px.colors.sequential.Viridis
    color_indices = [int(i * len(colors) / len(day_values)) for i in range(len(day_values))]

    fig.add_trace(
        go.Bar(
            x=df_aggregated.index,
            y=day_values,
            name='Операции',
            marker_color=[colors[idx % len(colors)] for idx in color_indices],
            hovertemplate=(
                f'Дата: {day_ts.strftime("%d.%m.%Y")}<br>' +
                'Час: %{x}<br>' +
                'Операций: %{y}<extra></extra>'
            )
        )
    )

    # Добавляем среднее значение
    mean_val = df_aggregated['Ср.знач'].mean()
    fig.add_trace(
        go.Scatter(
            x=[df_aggregated.index.min(), df_aggregated.index.max()],
            y=[mean_val, mean_val],
            mode='lines',
            name=f'Среднее по всем дням: {mean_val:.1f}',
            line=dict(color='#2E86AB', width=2, dash='dash'),
            hovertemplate=f'Среднее: {mean_val:.1f}<extra></extra>'
        )
    )

    # Добавляем 90-й перцентиль
    p90_val = df_aggregated['90%'].mean()
    fig.add_trace(
        go.Scatter(
            x=[df_aggregated.index.min(), df_aggregated.index.max()],
            y=[p90_val, p90_val],
            mode='lines',
            name=f'90-й перцентиль: {p90_val:.1f}',
            line=dict(color='#E63946', width=2, dash='dash'),
            hovertemplate=f'90-й перцентиль: {p90_val:.1f}<extra></extra>'
        )
    )

    # Настройка layout
    fig.update_layout(
        title=dict(
            text=title,
            x=0.5,
            font=dict(size=16, color='black', family='Arial')
        ),
        xaxis=dict(
            title='Час дня',
            tickmode='array',
            tickvals=list(range(0, 24, 2)),
            range=[-0.5, 23.5]
        ),
        yaxis=dict(
            title='Количество операций'
        ),
        height=500,
        width=1000,
        showlegend=True,
        template='plotly_white',
        hovermode='x unified',
        bargap=0.2
    )

    if save_path:
        fig.write_html(save_path, include_plotlyjs='cdn')

    return fig
