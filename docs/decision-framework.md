# Decision Framework

Consolidated from 3 files.


---

<!-- Source: decision-framework/decision-framework.md -->

# Decision-framework.md

## Accept
**Signals:**
- The output fully meets the task requirements with correct and complete information.
- No errors, misunderstandings, or ambiguities.
- The response aligns directly with the prompt’s instructions.
- Minor issues or stylistic improvements only, not affecting core content.
- The output requires no further revision or rewriting.

**Example cues:**
- "Looks good," "Correct as is," "No corrections needed."
- The output matches the scope of the task perfectly.

---

## Reject / Respecify
**Signals:**
- The output contains fundamental errors or misunderstandings that cannot be fixed through minor edits.
- The response misses key parts of the task or misinterprets the prompt.
- The output is inconsistent with the instructions or contains inaccuracies.
- The output is so flawed that rewriting from scratch is more efficient than editing.

**Example cues:**
- "Incorrect," "Does not match requirements," "Contains errors."
- The output is incomplete, off-topic, or fundamentally wrong.

---

## Redirect
**Signals:**
- The output is on the right track but needs clarification, additional context, or minor adjustments.
- The response shows partial understanding but requires guidance before proceeding.
- The agent produces similar errors repeatedly, indicating a need to fix the context or reset.

**Example cues:**
- "Needs clarification," "Please specify," "Add more detail here."
- Repeated apologies or rewrites of the same section suggest a redirection is needed.

---

This framework provides straightforward, actionable signals to classify outputs quickly and effectively.


---

<!-- Source: decision-framework/example-audit-and-summary.md -->

# Purpose of Review
Audit recent interactions with AI outputs based on the decision framework: accept, reject, or redirect. Reflect on whether the responses aligned with the signals and document lessons learned.

---

## 1. Accept

**Example: `doctorAvailability.js` implementation**

**Signals:**
- The code is well-structured, with clear separation of concerns.
- It enforces business hours, slot alignment, and conflict detection.
- The logic matches the described requirements (e.g., 30-minute slots, no overlaps, past time restrictions).
- No errors or major issues are present.
- The implementation includes helpful error messages, making it easy to understand and modify.

**Outcome:**
- **Response was accepted** because the output met all critical requirements, was correct, and provided a comprehensive, usable implementation.

**Reflection:**
- The signals for acceptance matched the output's correctness and completeness.
- No revisions were necessary.

---

## 2. Reject / Respecify

**Example: `recurring_appointment_scheduler.py`**

**Signals:**
- The code contains some issues that require a new approach (e.g., conflicts are detected by overlapping intervals, but the code does not handle edge cases like overlapping at boundaries).
- The code does not enforce strict validation for input date/time formats (though it raises errors on malformed input, it could be improved).
- The output attempts to implement the feature but has logical shortcomings (e.g., the conflict detection might not catch all overlaps in complex cases).

**Outcome:**
- **Response was rejected** because the code’s logic is flawed or incomplete, requiring a restart or significant revision.

**Lesson:**
- When the output has fundamental logical errors or does not fully meet the task’s needs, rejecting and requesting respecification is appropriate.

---

## 3. Redirect

**Example: `richAppointmentStatus.html` (the HTML/JS interface)**

**Signals:**
- The code is mostly functional but shows signs of needing clarification or additional context.
- For example, the `renderTable()` function relies on specific appointment statuses (`PENDING`, `CONFIRMED`), but the code does not handle potential edge cases like malformed appointment data.
- The code includes user prompts for rescheduling and cancelling, which could be improved with validation.
- Repeatedly, the interface calls functions that may silently fail or produce inconsistent UI states, indicating a need for clearer guidance or additional validation.

**Outcome:**
- **Response was redirected** because the output is on the right track but needs clarification, better validation, or additional context to be fully reliable.

**Lesson:**
- When outputs are mostly correct but require clarification or minor adjustments, redirecting helps guide improvements efficiently.

---

## 4. Discrepancies & Lessons

**Example:**
- The initial AI output for `recurring_appointment_scheduler.py` was somewhat functional but lacked comprehensive conflict handling and input validation.
- The signals for rejection (fundamental flaws) were met, but instead of outright rejecting, I prompted for clarification, leading to a redirect.

**Reflection:**
- The signals worked well to categorize outputs.
- When an output was close but flawed, redirect was the best response, saving time and guiding future improvements.
- Clearer signals for partial correctness could help automate some of this decision-making.

---

## Summary
- **Acceptance** was appropriate for well-structured, correct code (`doctorAvailability.js`).
- **Rejection** was necessary for flawed logic or incomplete features (`recurring_appointment_scheduler.py`).
- **Redirection** was suitable for interfaces or partial implementations needing clarification or minor fixes (`richAppointmentStatus.html`).


---

<!-- Source: decision-framework/refrence-code-files-for-decision.md -->

# Intentionally broken code files for refrence - required for the task 

```html
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Example Rich Appointment Manager</title>
  <style>
    body{ font-family: Arial, sans-serif; padding: 16px; }
    table{ border-collapse: collapse; width: 100%; }
    th, td{ border: 1px solid #ccc; padding: 8px; }
    .actions button{ margin-right: 6px; }
    #log{ white-space: pre-wrap; background: #f6f6f6; padding: 8px; border: 1px solid #ddd; }
  </style>
</head>
<body>
  <h1>Rich Appointment Manager Demo</h1>
  <section>
    <h2>Create Appointment</h2>
    <label>Patient ID: <input id="patientId" value="p1"></label>
    <label>Doctor ID: <input id="doctorId" value="d1"></label>
    <label>Date: <input id="date" type="date"></label>
    <label>Time: <input id="time" type="time" step="1800"></label>
    <button id="createBtn">Create</button>
  </section>

  <section>
    <h2>Availability</h2>
    <label>Availability Date: <input id="availDate" type="date"></label>
    <label>Time (HH:MM): <input id="availTime" type="time" step="1800"></label>
    <label>Doctor: <input id="availDoctor" value="d1"></label>
    <button id="addAvail">Add Availability Slot</button>
    <button id="listAvail">List Availability</button>
    <div id="availList"></div>
  </section>

  <section>
    <h2>Appointments</h2>
    <table id="aptsTable">
      <thead><tr><th>ID</th><th>Patient</th><th>Doctor</th><th>Datetime</th><th>Status</th><th>Actions</th></tr></thead>
      <tbody></tbody>
    </table>
  </section>

  <section>
    <h2>History / Log</h2>
    <div id="log"></div>
  </section>

  <script type="module">
    import { RichAppointmentManager, STATUSES, registerAvailabilityChecker } from './richAppointmentStatus.js';
    import { DoctorAvailabilityManager } from './doctorAvailability.js';

    const mgr = new RichAppointmentManager();
    const avail = new DoctorAvailabilityManager(mgr);
    registerAvailabilityChecker((doctorId, isoDatetime) => {
      // simple check: availability manager must have the exact hh:mm slot declared for the date
      const [date, time] = isoDatetime.split('T');
      const hhmm = time.split(':').slice(0,2).join(':');
      const list = avail.getAvailability(doctorId, date);
      return list.includes(hhmm);
    });

    const logEl = document.getElementById('log');
    function log(msg){
      const when = new Date().toISOString();
      logEl.textContent = when + ' - ' + msg + '\n' + logEl.textContent;
    }

    function renderTable(){
      const tbody = document.querySelector('#aptsTable tbody');
      tbody.textContent = '';
      for (const a of mgr.listAppointments()){
        const tr = document.createElement('tr');
        const tdId = document.createElement('td'); tdId.textContent = a.id; tr.appendChild(tdId);
        const tdP = document.createElement('td'); tdP.textContent = a.patientId; tr.appendChild(tdP);
        const tdD = document.createElement('td'); tdD.textContent = a.doctorId; tr.appendChild(tdD);
        const tdDt = document.createElement('td'); tdDt.textContent = a.datetime; tr.appendChild(tdDt);
        const tdS = document.createElement('td'); tdS.textContent = a.status; tr.appendChild(tdS);
        const tdActions = document.createElement('td'); tdActions.className = 'actions';

        if (a.status === STATUSES.PENDING){
          const btn = document.createElement('button'); btn.textContent = 'Confirm';
          btn.addEventListener('click', () => {
            try{ mgr.confirmAppointment(a.id, 'receptionist1'); log('Confirmed ' + a.id); renderTable(); }
            catch(e){ alert(e.message); log('Confirm failed: ' + e.message); }
          }); tdActions.appendChild(btn);
        }
        if (a.status === STATUSES.CONFIRMED){
          const btnC = document.createElement('button'); btnC.textContent = 'Complete';
          btnC.addEventListener('click', () => { try{ mgr.completeAppointment(a.id, 'doctor1'); log('Completed ' + a.id); renderTable(); } catch(e){ alert(e.message); log('Complete failed: ' + e.message); } });
          tdActions.appendChild(btnC);

          const btnR = document.createElement('button'); btnR.textContent = 'Reschedule';
          btnR.addEventListener('click', () => {
            const newDate = prompt('New date (YYYY-MM-DD):');
            const newTime = prompt('New time (HH:MM, 24h):');
            if (!newDate || !newTime) return;
            const iso = newDate + 'T' + newTime + ':00';
            try{ mgr.rescheduleAppointment(a.id, { datetime: iso, actor: 'receptionist1' }); log('Rescheduled ' + a.id + ' to ' + iso); renderTable(); } catch(e){ alert(e.message); log('Reschedule failed: ' + e.message); }
          });
          tdActions.appendChild(btnR);

          const btnX = document.createElement('button'); btnX.textContent = 'Cancel';
          btnX.addEventListener('click', () => {
            const actor = prompt('Who is cancelling? (actor id)'); if (!actor) return;
            try{ mgr.cancelAppointment(a.id, { actor }); log('Cancelled ' + a.id + ' by ' + actor); renderTable(); } catch(e){ alert(e.message); log('Cancel failed: ' + e.message); }
          });
          tdActions.appendChild(btnX);

          const btnN = document.createElement('button'); btnN.textContent = 'No-show';
          btnN.addEventListener('click', () => { try{ mgr.markNoShow(a.id, 'receptionist1'); log('Marked no-show ' + a.id); renderTable(); } catch(e){ alert(e.message); log('No-show failed: ' + e.message); } });
          tdActions.appendChild(btnN);
        }

        tr.appendChild(tdActions);
        tbody.appendChild(tr);
      }
    }

    document.getElementById('createBtn').addEventListener('click', () => {
      const patientId = document.getElementById('patientId').value.trim();
      const doctorId = document.getElementById('doctorId').value.trim();
      const date = document.getElementById('date').value;
      const time = document.getElementById('time').value;
      if (!patientId || !doctorId || !date || !time){ alert('all fields required'); return; }
      const iso = date + 'T' + time + ':00';
      try{
        const a = mgr.createAppointment({ patientId, doctorId, datetime: iso });
        log('Created ' + a.id);
        renderTable();
      }catch(e){ alert(e.message); log('Create failed: ' + e.message); }
    });

    document.getElementById('addAvail').addEventListener('click', () => {
      const doctorId = document.getElementById('availDoctor').value.trim();
      const date = document.getElementById('availDate').value;
      const time = document.getElementById('availTime').value;
      if (!doctorId || !date || !time){ alert('all fields required'); return; }
      try{
        avail.addSlot(doctorId, date, time);
        log('Added availability ' + doctorId + ' ' + date + ' ' + time);
      }catch(e){ alert(e.message); log('Add avail failed: ' + e.message); }
    });

    document.getElementById('listAvail').addEventListener('click', () => {
      const doctorId = document.getElementById('availDoctor').value.trim();
      const date = document.getElementById('availDate').value;
      if (!doctorId || !date){ alert('doctor and date required'); return; }
      const list = avail.getAvailability(doctorId, date);
      const el = document.getElementById('availList');
      el.textContent = '';
      if (list.length === 0) el.textContent = 'No availability';
      else el.textContent = list.join(', ');
    });

    // initial render
    renderTable();

  </script>
</body>
</html>

```

```javascript
// doctorAvailability.js
// Simple in-memory doctor availability manager enforcing business hours and non-overlapping 30-minute slots.

export class DoctorAvailabilityManager {
  constructor(appointmentManager = null){
    this.store = new Map(); // Map<doctorId, Map<date, Set<HH:MM>>>
    this.appointmentManager = appointmentManager;
    this.BUSINESS_START = 8 * 60; // 08:00
    this.BUSINESS_END = 18 * 60;  // 18:00
    this.SLOT_LENGTH = 30; // minutes
  }

  setAppointmentManager(appointmentManager){
    this.appointmentManager = appointmentManager;
  }

  static _normalizeDate(date){
    return String(date);
  }

  static _normalizeTime(time){
    const t = String(time);
    const parts = t.split(':');
    if (parts.length < 2) throw new Error('invalid time format');
    return parts[0].padStart(2,'0') + ':' + parts[1].padStart(2,'0');
  }

  static _timeToMinutes(hhmm){
    const [hh, mm] = hhmm.split(':').map(n => parseInt(n,10));
    return hh * 60 + mm;
  }

  _ensureDoctorMap(doctorId){
    if (!this.store.has(doctorId)) this.store.set(doctorId, new Map());
    return this.store.get(doctorId);
  }

  _isWithinBusinessHours(time){
    const start = DoctorAvailabilityManager._timeToMinutes(time);
    return start >= this.BUSINESS_START && (start + this.SLOT_LENGTH) <= this.BUSINESS_END;
  }

  _isAlignedSlot(time){
    const minutes = DoctorAvailabilityManager._timeToMinutes(time);
    return (minutes % this.SLOT_LENGTH) === 0;
  }

  _isPast(date, time){
    const iso = `${date}T${time}:00`;
    const then = new Date(iso);
    return then.getTime() < Date.now();
  }

  _hasConfirmedAppointment(doctorId, date, time){
    if (!this.appointmentManager || typeof this.appointmentManager.listAppointments !== 'function') return false;
    const iso = `${date}T${time}:00`;
    const list = this.appointmentManager.listAppointments() || [];
    return list.some(a => a.doctorId === doctorId && a.datetime === iso && a.status === 'CONFIRMED');
  }

  _overlapsExisting(doctorMap, nd, nt){
    const set = doctorMap.get(nd);
    if (!set) return false;
    const newStart = DoctorAvailabilityManager._timeToMinutes(nt);
    for (const existing of set){
      const exStart = DoctorAvailabilityManager._timeToMinutes(existing);
      if (Math.max(exStart, newStart) < Math.min(exStart + this.SLOT_LENGTH, newStart + this.SLOT_LENGTH)) {
        return true;
      }
    }
    return false;
  }

  addSlot(doctorId, date, time){
    if (!doctorId) throw new Error('doctorId required');
    if (!date) throw new Error('date required');
    if (!time) throw new Error('time required');
    const nd = DoctorAvailabilityManager._normalizeDate(date);
    const nt = DoctorAvailabilityManager._normalizeTime(time);

    if (!this._isAlignedSlot(nt)) throw new Error('slot must align to 30 minute boundaries');
    if (!this._isWithinBusinessHours(nt)) throw new Error('slot outside business hours (08:00-18:00)');
    if (this._isPast(nd, nt)) throw new Error('cannot create availability in the past');

    const dm = this._ensureDoctorMap(doctorId);
    if (this._hasConfirmedAppointment(doctorId, nd, nt)) {
      throw new Error('cannot add availability: confirmed appointment exists for this slot');
    }
    if (this._overlapsExisting(dm, nd, nt)) {
      throw new Error('slot overlaps existing availability');
    }

    const set = dm.get(nd) || new Set();
    set.add(nt);
    dm.set(nd, set);
    return Array.from(set).sort();
  }

  removeSlot(doctorId, date, time){
    const dm = this.store.get(doctorId);
    if (!dm) return [];
    const nd = DoctorAvailabilityManager._normalizeDate(date);
    const nt = DoctorAvailabilityManager._normalizeTime(time);
    const set = dm.get(nd);
    if (!set) return [];
    set.delete(nt);
    if (set.size === 0) dm.delete(nd);
    return Array.from(set).sort();
  }

  setAvailability(doctorId, date, times = []){
    if (!doctorId) throw new Error('doctorId required');
    if (!date) throw new Error('date required');
    const nd = DoctorAvailabilityManager._normalizeDate(date);
    const dm = this._ensureDoctorMap(doctorId);
    const normalized = (times || []).map(DoctorAvailabilityManager._normalizeTime).sort();

    for (let i = 0; i < normalized.length; i++){
      const nt = normalized[i];
      if (!this._isAlignedSlot(nt)) throw new Error('all slots must align to 30 minute boundaries');
      if (!this._isWithinBusinessHours(nt)) throw new Error('slots must be within business hours (08:00-18:00)');
      if (this._isPast(nd, nt)) throw new Error('cannot create availability in the past');
      if (this._hasConfirmedAppointment(doctorId, nd, nt)) throw new Error('a confirmed appointment exists for one of the slots');
      for (let j = i+1; j < normalized.length; j++){
        const si = DoctorAvailabilityManager._timeToMinutes(normalized[i]);
        const sj = DoctorAvailabilityManager._timeToMinutes(normalized[j]);
        if (Math.max(si, sj) < Math.min(si + this.SLOT_LENGTH, sj + this.SLOT_LENGTH)) {
          throw new Error('provided slots overlap each other');
        }
      }
    }

    dm.set(nd, new Set(normalized));
    return this.getAvailability(doctorId, nd);
  }

  getAvailability(doctorId, date){
    const dm = this.store.get(doctorId);
    if (!dm) return [];
    const nd = DoctorAvailabilityManager._normalizeDate(date);
    const set = dm.get(nd);
    return set ? Array.from(set).sort() : [];
  }

  listAvailability(doctorId){
    const dm = this.store.get(doctorId);
    if (!dm) return {};
    const out = {};
    for (const [date, set] of dm.entries()){
      out[date] = Array.from(set).sort();
    }
    return out;
  }

  isSlotAvailable(doctorId, isoDatetime){
    if (!isoDatetime) return false;
    const [date, timePart] = String(isoDatetime).split('T');
    if (!date || !timePart) return false;
    const hhmm = timePart.split(':').slice(0,2).join(':');
    const times = this.getAvailability(doctorId, date);
    return times.includes(timePart) || times.includes(hhmm);
  }
}

```

```javascript
// richAppointmentStatus.js
// Appointment lifecycle manager (in-memory) with strict transition rules and availability hook.

export const STATUSES = Object.freeze({
  PENDING: 'PENDING',
  CONFIRMED: 'CONFIRMED',
  COMPLETED: 'COMPLETED',
  CANCELLED: 'CANCELLED',
  NO_SHOW: 'NO_SHOW'
});

// Availability checker hook: function(doctorId, isoDatetime) => boolean
let __availabilityChecker = null;
export function registerAvailabilityChecker(fn){
  __availabilityChecker = (typeof fn === 'function') ? fn : null;
}

function nowISOString(){ return new Date().toISOString(); }

function validateIsoDatetime(iso){
  const d = new Date(iso);
  if (isNaN(d)) throw new Error('Invalid datetime');
  return iso;
}

class RichAppointmentManager {
  constructor(){
    this._store = new Map(); // id -> appointment
    this._seq = 1;
  }

  _nextId(){ return `apt_${this._seq++}`; }
  _clone(obj){ return JSON.parse(JSON.stringify(obj)); }

  _ensureExists(id){
    const a = this._store.get(id);
    if (!a) throw new Error('Appointment not found: ' + id);
    return a;
  }

  _isPastDatetime(iso){
    const d = new Date(iso);
    if (isNaN(d)) throw new Error('Invalid datetime');
    return d.getTime() < Date.now();
  }

  // Conflict: same doctor, same datetime, and status not CANCELLED
  _doctorConflict(doctorId, datetime, ignoreAppointmentId = null){
    for (const a of this._store.values()){
      if (a.id === ignoreAppointmentId) continue;
      if (a.doctorId === doctorId && a.datetime === datetime && a.status !== STATUSES.CANCELLED) return true;
    }
    return false;
  }

  createAppointment({ patientId, doctorId, datetime, meta }){
    if (!patientId) throw new Error('patientId required');
    if (!doctorId) throw new Error('doctorId required');
    if (!datetime) throw new Error('datetime required');

    const iso = validateIsoDatetime(datetime);
    if (this._isPastDatetime(iso)) throw new Error('Appointment datetime is in the past');

    // availability check if registered
    if (__availabilityChecker){
      const ok = __availabilityChecker(doctorId, iso);
      if (!ok) throw new Error('Appointment must be within a declared available slot');
    }

    if (this._doctorConflict(doctorId, iso)) throw new Error('Scheduling conflict: doctor already booked for this slot');

    const id = this._nextId();
    const at = nowISOString();
    const apt = {
      id,
      patientId,
      doctorId,
      datetime: iso,
      status: STATUSES.PENDING,
      meta: Object.assign({}, meta || {}, { createdAt: at }),
      history: [ { at, from: null, to: STATUSES.PENDING, note: 'created' } ]
    };
    this._store.set(id, apt);
    return this._clone(apt);
  }

  listAppointments(){
    return Array.from(this._store.values()).map(a => this._clone(a));
  }

  getAppointment(id){
    const a = this._store.get(id);
    return a ? this._clone(a) : null;
  }

  _transition(id, targetStatus, actor = null, note = null){
    const apt = this._ensureExists(id);
    const current = apt.status;
    if (current === targetStatus) return this._clone(apt);

    // Allowed transitions are enforced per spec
    const allowedFromPending = new Set([STATUSES.CONFIRMED]);
    const allowedFromConfirmed = new Set([STATUSES.COMPLETED, STATUSES.CANCELLED, STATUSES.NO_SHOW]);

    const allowed = (current === STATUSES.PENDING) ? allowedFromPending
                   : (current === STATUSES.CONFIRMED) ? allowedFromConfirmed
                   : new Set();

    if (!allowed.has(targetStatus)){
      throw new Error(`Invalid transition from ${current} to ${targetStatus}`);
    }

    // Special guard: confirming must re-check scheduling
    if (targetStatus === STATUSES.CONFIRMED){
      if (this._doctorConflict(apt.doctorId, apt.datetime, apt.id)){
        throw new Error('Cannot confirm: scheduling conflict with another appointment');
      }
    }

    apt.status = targetStatus;
    apt.meta = apt.meta || {};
    const at = nowISOString();
    const change = { at, from: current, to: targetStatus, by: actor || null, note: note || null };
    apt.history.push(change);
    apt.meta.lastStatusChange = change;
    return this._clone(apt);
  }

  confirmAppointment(id, actor = null, note = 'confirmed'){
    return this._transition(id, STATUSES.CONFIRMED, actor, note);
  }

  completeAppointment(id, actor = null, note = 'completed'){
    return this._transition(id, STATUSES.COMPLETED, actor, note);
  }

  // Per reviewed plan/spec: only allow cancellation of CONFIRMED appointments.
  cancelAppointment(id, options = {}){
    const apt = this._ensureExists(id);
    const current = apt.status;
    if (current === STATUSES.COMPLETED) throw new Error('Completed appointments cannot be cancelled');
    if (current === STATUSES.CANCELLED) throw new Error('Appointment is already cancelled');
    if (current !== STATUSES.CONFIRMED) throw new Error('Only CONFIRMED appointments can be cancelled');

    const actor = options.actor || null;
    const note = options.note || 'cancelled';

    apt.status = STATUSES.CANCELLED;
    apt.meta = apt.meta || {};
    const at = nowISOString();
    apt.meta.cancelledAt = at;
    if (actor) apt.meta.cancelledBy = actor;

    // Do NOT store user-provided free-text reasons in meta or history
    const change = { at, from: current, to: STATUSES.CANCELLED, by: actor || null, note };
    apt.history.push(change);
    apt.meta.lastStatusChange = change;
    return this._clone(apt);
  }

  markNoShow(id, actor = null, note = 'no-show'){
    return this._transition(id, STATUSES.NO_SHOW, actor, note);
  }

  // Reschedule allowed for PENDING and CONFIRMED (per project additions)
  rescheduleAppointment(appointmentId, { datetime, actor = null, note = null } = {}){
    if (!appointmentId) throw new Error('appointmentId required');
    if (!datetime) throw new Error('datetime required');

    const apt = this._ensureExists(appointmentId);
    if (![STATUSES.PENDING, STATUSES.CONFIRMED].includes(apt.status)){
      throw new Error(`Cannot reschedule appointment in status ${apt.status}`);
    }

    const iso = validateIsoDatetime(datetime);
    if (this._isPastDatetime(iso)) throw new Error('Cannot reschedule to a past datetime');

    if (this._doctorConflict(apt.doctorId, iso, apt.id)){
      throw new Error('Reschedule would create a scheduling conflict for the doctor');
    }

    if (__availabilityChecker){
      const ok = __availabilityChecker(apt.doctorId, iso);
      if (!ok) throw new Error('Reschedule must be within a declared available slot');
    }

    const previous = apt.datetime;
    apt.datetime = iso;
    const entry = { at: nowISOString(), from: previous, to: iso, actor: actor || null, note: note || 'rescheduled' };
    apt.history.push(entry);
    apt.meta.lastStatusChange = entry;
    return this._clone(apt);
  }
}

export { RichAppointmentManager };

```

```python
"""Recurring Appointment Scheduler

Simple implementation using Python standard library.
Provides RecurringAppointmentScheduler that schedules weekly recurring appointments
and checks for double-booking conflicts against an existing list of appointments.

Includes a small unittest suite at the bottom of the file.

Notes:
- Appointment datetimes are naive (no timezone handling).
- Existing appointments should be a list of dicts with keys: 'doctorId', 'datetime' (ISO string), optional 'status'.
- Appointments with status == 'CANCELLED' are ignored for conflict detection; all other statuses block slots.
"""

from __future__ import annotations
import datetime
from typing import List, Dict, Any
import unittest


class RecurringAppointmentScheduler:
    def __init__(self, slot_minutes: int = 30):
        if slot_minutes <= 0:
            raise ValueError("slot_minutes must be positive")
        self.slot_minutes = int(slot_minutes)

    def _parse_date_time(self, date_str: str, time_str: str) -> datetime.datetime:
        # Accepts 'YYYY-MM-DD' and 'HH:MM' (24-hour). Raises ValueError on bad input.
        try:
            return datetime.datetime.strptime(f"{date_str}T{time_str}", "%Y-%m-%dT%H:%M")
        except Exception:
            raise ValueError("start_date must be 'YYYY-MM-DD' and start_time must be 'HH:MM'")

    def _iso(self, dt: datetime.datetime) -> str:
        return dt.replace(second=0, microsecond=0).isoformat()

    def _interval_overlap(self, a_start: datetime.datetime, a_end: datetime.datetime,
                          b_start: datetime.datetime, b_end: datetime.datetime) -> bool:
        # Overlap when the intersection length > 0
        latest_start = a_start if a_start >= b_start else b_start
        earliest_end = a_end if a_end <= b_end else b_end
        return latest_start < earliest_end

    def _conflicts_with_existing(self, doctor_id: str, candidate_start: datetime.datetime,
                                 existing: List[Dict[str, Any]]) -> Dict[str, Any] | None:
        candidate_end = candidate_start + datetime.timedelta(minutes=self.slot_minutes)
        for ap in existing:
            try:
                if ap.get('doctorId') != doctor_id:
                    continue
                status = ap.get('status')
                if status is not None and str(status).upper() == 'CANCELLED':
                    continue
                # parse existing datetime
                existing_dt = datetime.datetime.fromisoformat(ap['datetime'])
                existing_end = existing_dt + datetime.timedelta(minutes=self.slot_minutes)
                if self._interval_overlap(candidate_start, candidate_end, existing_dt, existing_end):
                    return ap
            except Exception:
                # If an existing record is malformed, consider it a conflict to be safe
                return ap
        return None

    def schedule_recurring(self, patient_id: str, doctor_id: str,
                           start_date: str, start_time: str, weeks: int,
                           existing_appointments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Schedule a weekly recurring appointment.

        Returns a list of appointment dicts with keys: patientId, doctorId, datetime (ISO), status.
        Raises ValueError on invalid input or when a conflict is detected.
        """
        if not patient_id or not doctor_id:
            raise ValueError('patient_id and doctor_id are required')
        if weeks <= 0:
            raise ValueError('weeks must be a positive integer')
        existing = existing_appointments or []

        base_dt = self._parse_date_time(start_date, start_time)
        now = datetime.datetime.now()
        if base_dt < now:
            raise ValueError('start datetime must be in the future')

        scheduled = []
        for i in range(weeks):
            occ = base_dt + datetime.timedelta(weeks=i)
            conflict = self._conflicts_with_existing(doctor_id, occ, existing)
            if conflict:
                raise ValueError(f"Conflict detected for {occ.isoformat()} with existing appointment: {conflict}")
            # also check conflicts among the newly scheduled occurrences (no double-booking within the new set)
            for s in scheduled:
                s_dt = datetime.datetime.fromisoformat(s['datetime'])
                s_end = s_dt + datetime.timedelta(minutes=self.slot_minutes)
                occ_end = occ + datetime.timedelta(minutes=self.slot_minutes)
                if self._interval_overlap(s_dt, s_end, occ, occ_end):
                    raise ValueError(f"Internal conflict between generated occurrences: {s_dt} and {occ}")

            apt = {
                'patientId': patient_id,
                'doctorId': doctor_id,
                'datetime': self._iso(occ),
                'status': 'PENDING'
            }
            scheduled.append(apt)

        return scheduled


# ---------------------- Unit tests ----------------------

class TestRecurringAppointmentScheduler(unittest.TestCase):
    def setUp(self):
        self.scheduler = RecurringAppointmentScheduler(slot_minutes=30)
        # a helper to compute iso datetimes
        self.today = (datetime.datetime.now() + datetime.timedelta(days=1)).date()

    def test_schedule_success(self):
        start_date = self.today.strftime('%Y-%m-%d')
        start_time = '09:00'
        result = self.scheduler.schedule_recurring('p1', 'd1', start_date, start_time, 4, [])
        self.assertEqual(len(result), 4)
        # check weekly spacing
        dt0 = datetime.datetime.fromisoformat(result[0]['datetime'])
        dt1 = datetime.datetime.fromisoformat(result[1]['datetime'])
        self.assertEqual((dt1 - dt0).days, 7)

    def test_conflict_with_existing(self):
        start_date = self.today.strftime('%Y-%m-%d')
        start_time = '10:00'
        # create an existing appointment that overlaps the second occurrence (week 1 offset)
        second_occ = datetime.datetime.strptime(f"{start_date}T{start_time}", "%Y-%m-%dT%H:%M") + datetime.timedelta(weeks=1)
        existing = [{'doctorId': 'd1', 'datetime': second_occ.isoformat(), 'status': 'CONFIRMED'}]
        with self.assertRaises(ValueError):
            self.scheduler.schedule_recurring('p1', 'd1', start_date, start_time, 3, existing)

    def test_invalid_weeks(self):
        start_date = self.today.strftime('%Y-%m-%d')
        start_time = '11:00'
        with self.assertRaises(ValueError):
            self.scheduler.schedule_recurring('p1', 'd1', start_date, start_time, 0, [])

    def test_past_start_date(self):
        yesterday = (datetime.datetime.now() - datetime.timedelta(days=1)).date()
        start_date = yesterday.strftime('%Y-%m-%d')
        start_time = '12:00'
        with self.assertRaises(ValueError):
            self.scheduler.schedule_recurring('p1', 'd1', start_date, start_time, 2, [])

    def test_internal_conflict_generation(self):
        # schedule with slot_minutes large enough to overlap generated occurrences
        scheduler2 = RecurringAppointmentScheduler(slot_minutes=24*60)  # 1 day slots -> weekly occurrences will overlap
        start_date = self.today.strftime('%Y-%m-%d')
        start_time = '08:00'
        with self.assertRaises(ValueError):
            scheduler2.schedule_recurring('p1', 'd1', start_date, start_time, 2, [])


if __name__ == '__main__':
    unittest.main()

```
