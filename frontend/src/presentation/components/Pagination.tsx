interface Props {
  page: number;
  pages: number;
  total: number;
  pageSize: number;
  onPageChange: (page: number) => void;
  onPageSizeChange: (size: number) => void;
}

export function Pagination({
  page,
  pages,
  total,
  pageSize,
  onPageChange,
  onPageSizeChange,
}: Props) {
  return (
    <div className="pagination">
      <span className="hint">Всего заявок: {total}</span>
      <div className="pagination-controls">
        <button disabled={page <= 1} onClick={() => onPageChange(page - 1)}>
          ← Назад
        </button>
        <span>
          Стр. {page} из {pages}
        </span>
        <button disabled={page >= pages} onClick={() => onPageChange(page + 1)}>
          Вперёд →
        </button>
        <select
          value={pageSize}
          onChange={(e) => onPageSizeChange(Number(e.target.value))}
          aria-label="Размер страницы"
        >
          {[5, 10, 20, 50].map((n) => (
            <option key={n} value={n}>
              {n} / стр.
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}
