import {
  type ListParams,
  type SortBy,
  type SortOrder,
  PRIORITY_LABELS,
  STATUS_LABELS,
  hasActiveFilters,
} from '../../domain/ticket';

interface Props {
  params: ListParams;
  onChange: (patch: Partial<ListParams>) => void;
}

export function Filters({ params, onChange }: Props) {
  return (
    <div className="card filters">
      <input
        className="search"
        type="search"
        value={params.search}
        onChange={(e) => onChange({ search: e.target.value })}
        placeholder="Поиск по заголовку и описанию…"
        aria-label="Поиск"
      />

      <select
        value={params.status}
        onChange={(e) =>
          onChange({ status: e.target.value as ListParams['status'] })
        }
        aria-label="Фильтр по статусу"
      >
        <option value="">Все статусы</option>
        {Object.entries(STATUS_LABELS).map(([value, label]) => (
          <option key={value} value={value}>
            {label}
          </option>
        ))}
      </select>

      <select
        value={params.priority}
        onChange={(e) =>
          onChange({ priority: e.target.value as ListParams['priority'] })
        }
        aria-label="Фильтр по приоритету"
      >
        <option value="">Все приоритеты</option>
        {Object.entries(PRIORITY_LABELS).map(([value, label]) => (
          <option key={value} value={value}>
            {label}
          </option>
        ))}
      </select>

      <select
        value={params.sort_by}
        onChange={(e) => onChange({ sort_by: e.target.value as SortBy })}
        aria-label="Поле сортировки"
      >
        <option value="created_at">По дате создания</option>
        <option value="priority">По приоритету</option>
      </select>

      <button
        className="sort-order"
        title={params.sort_order === 'desc' ? 'По убыванию' : 'По возрастанию'}
        onClick={() =>
          onChange({
            sort_order: (params.sort_order === 'desc'
              ? 'asc'
              : 'desc') as SortOrder,
          })
        }
      >
        {params.sort_order === 'desc' ? '↓' : '↑'}
      </button>

      {hasActiveFilters(params) && (
        <button
          className="link"
          onClick={() => onChange({ search: '', status: '', priority: '' })}
        >
          Сбросить
        </button>
      )}
    </div>
  );
}
