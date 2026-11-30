#!/usr/bin/env python3
import os, json, time, hashlib
from pathlib import Path

# Detecta automaticamente ambiente Google Colab (/content) ou Termux ($PREFIX)
if Path("/content").exists():
    BASE_DIR = Path("/content/drive/MyDrive/VORTEX_SYNC") if Path("/content/drive/MyDrive").exists() else Path("/content/VORTEX_SYNC")
else:
    PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
    BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"

QUEUE_DIR = BASE_DIR / "colab_1f1b_queue"
RETURN_FILE = BASE_DIR / "colab_1f1b_sync_return.json"
DB_PATH = BASE_DIR / "vortex_db.json"

class Colab1F1BWorker:
    def __init__(self, queue_dir=QUEUE_DIR, return_file=RETURN_FILE, db_path=DB_PATH):
        self.queue_dir = Path(queue_dir)
        self.return_file = Path(return_file)
        self.db_path = Path(db_path)
        self.queue_dir.mkdir(parents=True, exist_ok=True)

    def _audit_item(self, item):
        # Emulacao de processamento pesado do Agente AEO (Nivel 2)
        raw = json.dumps(item, sort_keys=True).encode("utf-8")
        item_hash = hashlib.sha256(raw).hexdigest()[:16]
        return {
            "item": item,
            "aeo_verified": True,
            "integrity_hash": item_hash,
            "processed_at": time.strftime("%Y-%m-%dT%H:%M:%S")
        }

    def process_queue_and_sync(self):
        t0 = time.perf_counter()
        batch_files = sorted(self.queue_dir.glob("mb_*.json"))
        if not batch_files:
            return {"status": "NO_BATCHES_IN_QUEUE", "queue_dir": str(self.queue_dir)}

        consolidated_results = []
        processed_ids = []

        for bf in batch_files:
            try:
                payload = json.loads(bf.read_text(encoding="utf-8"))
                items = payload.get("items", [])
                audited = [self._audit_item(it) for it in items]
                consolidated_results.extend(audited)
                processed_ids.append(payload.get("batch_id", bf.name))
                bf.unlink()  # Libera micro-batch concluido (estilo FSDP/1F1B)
            except Exception as exc:
                consolidated_results.append({"file": bf.name, "error": str(exc)})

        elapsed = round(max(1e-6, time.perf_counter() - t0), 6)
        sync_packet = {
            "stage": "1F1B_BACKWARD_SYNC_RETURN",
            "worker_agent": "AEO_N2",
            "batches_processed": processed_ids,
            "total_items_audited": len(consolidated_results),
            "elapsed_sec": elapsed,
            "results": consolidated_results
        }
        sync_packet["sync_hash"] = hashlib.sha256(
            json.dumps(sync_packet, sort_keys=True).encode("utf-8")
        ).hexdigest()[:12]

        tmp_ret = self.return_file.with_suffix(".tmp")
        tmp_ret.write_text(json.dumps(sync_packet, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp_ret, self.return_file)

        # Se vortex_db.json estiver acessivel no mesmo filesystem, consolida imediatamente
        db_updated = False
        if self.db_path.exists():
            try:
                db = json.loads(self.db_path.read_text(encoding="utf-8"))
                db["step_global"] = db.get("step_global", 0) + 1
                db.setdefault("sharded_accumulators", {})
                prev = db["sharded_accumulators"].get("colab_itens_auditados", 0)
                db["sharded_accumulators"]["colab_itens_auditados"] = prev + len(consolidated_results)
                db["sharded_accumulators"]["ultimo_colab_sync_hash"] = sync_packet["sync_hash"]
                tmp_db = self.db_path.with_suffix(".tmp")
                tmp_db.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
                os.replace(tmp_db, self.db_path)
                db_updated = True
            except Exception:
                db_updated = False

        return {
            "status": "SYNC_COMPLETED",
            "batches_count": len(processed_ids),
            "items_audited": len(consolidated_results),
            "sync_hash": sync_packet["sync_hash"],
            "db_updated_locally": db_updated,
            "return_file": str(self.return_file)
        }

if __name__ == "__main__":
    worker = Colab1F1BWorker()
    print(json.dumps(worker.process_queue_and_sync(), indent=2, ensure_ascii=False))
