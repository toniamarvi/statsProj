import { GripVertical } from "lucide-react";
import {
  DndContext,
  KeyboardSensor,
  PointerSensor,
  closestCenter,
  useSensor,
  useSensors,
  type DragEndEvent,
} from "@dnd-kit/core";
import {
  SortableContext,
  arrayMove,
  rectSortingStrategy,
  sortableKeyboardCoordinates,
  useSortable,
} from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import type { ActionCardData } from "../types";
import { ActionCard } from "./ActionCard";

interface Props {
  cards: ActionCardData[];
  onReorder: (cards: ActionCardData[]) => void;
}

/** Key Analysis cards. Drag (or use the keyboard on the handle) to reorder. */
export function CardGrid({ cards, onReorder }: Props) {
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 5 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );

  const onDragEnd = ({ active, over }: DragEndEvent) => {
    if (!over || active.id === over.id) return;
    const from = cards.findIndex((c) => c.key === active.id);
    const to = cards.findIndex((c) => c.key === over.id);
    onReorder(arrayMove(cards, from, to));
  };

  return (
    <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={onDragEnd}>
      <SortableContext items={cards.map((c) => c.key)} strategy={rectSortingStrategy}>
        <div className="card-grid">
          {cards.map((c) => (
            <SortableCard key={c.key} card={c} />
          ))}
        </div>
      </SortableContext>
    </DndContext>
  );
}

function SortableCard({ card }: { card: ActionCardData }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({
    id: card.key,
  });
  return (
    <div
      ref={setNodeRef}
      className={isDragging ? "sortable dragging" : "sortable"}
      style={{ transform: CSS.Transform.toString(transform), transition }}
    >
      <ActionCard
        card={card}
        dragHandle={
          <button
            type="button"
            className="drag-handle"
            aria-label={`Move ${card.title}`}
            title="Drag to reorder"
            {...attributes}
            {...listeners}
          >
            <GripVertical size={16} />
          </button>
        }
      />
    </div>
  );
}
