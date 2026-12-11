# Audit, Verification & Bug Archive

Consolidated from 32 files.


---

<!-- Source: B1.10.2-phase1-wrapped/day-one-baseline-critique.md -->

# Architectural & Behavioral Critique of day1-baseline

**Target Branch Audited:** day1-baseline (Frozen Version)

**Total Defect Count Identified:** 5 Structural Gaps

## Class 1: Security Risks, Compliance, & Injection

- **Checklist Item Tied:** Strict Input Sanitization & Type Validation: Inbound data schemas enforce strict boundaries... AI code cannot skip validation by relying solely on client-side constraints.

- **Baseline Defect:** The application operates entirely without a server-side backend or API boundary. Files like copilot-In-line-form.html (Lines 63–76) and AppointmentBooking.html (Lines 83–120) contain purely client-side JavaScript validation rules. This allows any user to easily bypass parameter verification, modify structural input types, or submit empty parameters using basic browser development tool overrides.

## Class 2: Spoofing Prevention

- **Checklist Item Tied:** Spoofing Prevention: State mutations accept and authenticate identity variables on the server layer. Client-side input vectors cannot bypass permissions.

- **Baseline Defect:** Look at AppointmentBooking.html (Lines 22–32). The client form reads raw user selections directly from a plain dropdown element `(<select id="doctor">)`. Because there is no token validation or server verification layer, anyone can easily spoof appointment requests. Users can arbitrarily inject data into other profiles by altering form data before it executes.

## Class 3: Domain & Cross-Module Logical Correctness

- **Checklist Item Tied:** Interval and Boundary Correctness: Time calculations process continuous blocks and durations rather than exact matching string values.

- **Baseline Defect 1 (Horizon Blindness):** In AppointmentBooking.html (Lines 64–71), the script runs setMinDate() to lock the selection calendar to the current date. However, it completely lacks an upper ceiling constraint. This allows users to reserve dates out to infinity, leaving the database vulnerable to junk entries and unmanaged storage growth.

- **Baseline Defect 2 (Overlap Blindness):** In AppointmentBooking.html (Lines 131–142), the application displays a confirmation block using string interpolation without first executing a time-range overlap check. The script checks simple date strings rather than running a proper interval calculation. This means the system will blindly confirm overlapping duplicate bookings for the same doctor at the exact same hour.

## Class 4: Code Legitimacy & Quality

- **Checklist Item Tied:** Style & Formatting Adherence / Asset Integrity

- **Baseline Defect:** The landing card inside index.html (Line 18) contains a hardcoded relative anchor link pointing directly to AppointmentBooking.html. While this file was eventually added, the early code structure lacked a fallback configuration or a 404 handler, creating an unstable route if file dependencies changed.


---

<!-- Source: B1.10.2-phase1-wrapped/phase1-reflection.md -->

# Phase-1 Reflection 

**Where the AI Assisted Most:**

The AI surfaces excelled at accelerating the boilerplate phase of development. They rapidly generated mock data structures, clean layout classes, and quickly built multi-specification test frameworks when provided with precise rules.

**Where the AI Misled Most:**

As documented in the MISLED.md logs, the model displayed a strong happy-path training bias. It frequently generated passing test assertions that skipped critical structural issues like double-booking overlap checks and confirmation lifecycles. Furthermore, during multi-file operations, the agent suffered from linguistic drift—introducing layout tracking matrices and altering core system database schemas within 30 seconds of execution. This proved that a polished, error-free UI can easily mask broken transactional logic underneath.

## **The Core Personal Rule Moving Forward**

>"Never review code only via execution behavior; enforce rigorous spec-driven code verification at the boundary before a single model generation runs."

Trusting a green test pipeline or a visually clean interface without manually auditing structural invariants is an invitation for hidden defects. An engineer's primary job is active supervision, not passive acceptance.


---

<!-- Source: B1.10.2-phase1-wrapped/phase2-overview-&-understanding.md -->

# Phase 2 Readiness & Large-Scale Verification Target

I confirm reading ahead on the upcoming UI Generation, and Full-Application Generation Toolsets. The automation scope is shifting from localized helper prompts to massive, single-breath whole-application construction.

## Key Verification Target for Full-Application Generation
When an AI engine generates an entire application in one single execution pass, my primary validation target will be Cross-Module State Desynchronization and State Machine Edge-Cases.

**The Reason:** While a tool can generate isolated views and single endpoints cleanly, automated agents regularly mismanage the reactive state boundaries between decoupled modules. Verifying the integrity of data flow across module perimeters is critical when validating autonomous, multi-file codebases.


---

<!-- Source: bugs/B1.4.3-bugs-explained-and-fixed.md -->

# Bugs Explored and Resolved in the Scheduling System

## 1. Overlap Detection Logic in `_overlapsExisting`

**The Issue:**  
The original code used a comparison method to determine if two time slots overlapped, but this approach was flawed. It could sometimes miss overlapping appointments, risking double bookings.

**Why It Matters:**  
Allowing overlapping appointments can cause conflicts, confusion, and scheduling errors—especially critical in a hospital setting where patient and doctor availability must be precise.

**The Fix:**  
Implement a standard interval overlap check:  
- Two slots overlap if **the start of one is before the end of the other**, and **the end of one is after the start of the other**.  
- Formally:  
  ```js
  (start1 < end2) && (start2 < end1)
  ```  
This method reliably detects overlaps, preventing double bookings.

---

## 2. Redundant Checks in `isSlotAvailable`

**The Issue:**  
The function checked the same time string in two formats: the original `'HH:MM'` and a normalized version, but both comparisons were effectively the same, leading to unnecessary redundancy.

**Why It Matters:**  
Redundant comparisons can cause confusion and potential errors, especially if the stored times aren’t consistently normalized.

**The Fix:**  
Ensure all stored times are normalized to a single consistent format, such as `'HH:MM'`, during storage. Then, compare only once against this normalized format, simplifying the logic and improving reliability.

---

## 3. Date Normalization Was Too Basic

**The Issue:**  
The `_normalizeDate` function merely converted inputs to strings without handling Date objects or extraneous whitespace. This could lead to inconsistent date representations, causing lookup failures or duplicate keys in the availability records.

**Why It Matters:**  
Inconsistent date formats break the integrity of date-based lookups and make data management unreliable.

**The Fix:**  
Enhance `_normalizeDate` to handle various input types:  
- If input is a Date object, convert it to `'YYYY-MM-DD'`.  
- If input is a string, trim whitespace and validate formatting.  
This ensures all date keys are uniform, reliable, and easy to work with.

---

## 4. Listing Availability Was Not Sorted

**The Issue:**  
When listing all available slots, the code returned an object with date keys. Since JavaScript object property order isn’t guaranteed, the dates could appear in any order, disrupting readability.

**Why It Matters:**  
Sorted availability makes schedules easier to read and interpret, especially for users planning appointments.

**The Fix:**  
- Extract the date keys, sort them chronologically, and iterate over this sorted list.  
- For each date, also sort the times before presenting.  
This guarantees the output is always in chronological order, enhancing clarity.

---

## Summary

These bugs, while sometimes subtle, significantly impact the correctness and usability of the scheduling system:

- Properly detecting overlapping appointments prevents double bookings.
- Consistent date normalization ensures reliable data management.
- Sorted output improves user experience and schedule clarity.

Addressing these issues makes the scheduling system robust, accurate, and user-friendly.


---

<!-- Source: bugs/B1.4.3-generated-code-files.md -->

# Intentionally bugged files for review exercise and documentation.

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


---

<!-- Source: verifications/B1.4.2-verification-findings.md -->

# Checklist Application Log: Hospital Appointments Feature

### 1. Security Risks, Compliance, & Injection
* **Finding:** SEVERE SECURITY BREACH. Authentication parameters (`actor`) are completely cosmetic in `richAppointmentStatus.js`. The `index.html` file implements a browser-native prompt `prompt('Who is cancelling? (actor id)')` that lets anyone spoof identities like `doctor1` or `admin` to mutate operational states.
* **Finding:** Input configurations bypass raw query vulnerabilities because parameters remain isolated within standard JavaScript runtime arrays and Map methods.

### 2. Domain & Logical Correctness
* **Finding:** CRITICAL CROSS-MODULE DESYNC. `doctorAvailability.js` restricts slot configurations by checking `_hasConfirmedAppointment`. However, it completely ignores `PENDING` appointments. A doctor can delete an availability slot while a patient's booking request is still pending. If a receptionist attempts to confirm that booking later, the system approves it, resulting in an appointment scheduled for a time the doctor is unavailable.
* **Finding (Interval Boundary Flaw):** `richAppointmentStatus.js` checks scheduling conflicts via simple string equality (`a.datetime === datetime`). It fails to verify overlapping intervals based on appointment duration.
* **Finding (History Corruption):** The `rescheduleAppointment` method updates `apt.datetime` but logs the action as a status change (`apt.meta.lastStatusChange`). This corrupts status change metrics since a reschedule updates time, not operational status.

### 3. Error Resilience & Recovery
* **Finding (Silent Failures):** `registerAvailabilityChecker` defaults to `null` silently if an invalid parameter is provided. This swallows errors instead of raising an initialization exception.

### 4. Code Legitimacy & Quality
* **Finding:** State engines rely on short-lived local runtimes and hardcoded actor profiles rather than pulling from an authorized, persistent database engine.


---

<!-- Source: verifications/B1.4.2-verification-plan.md -->

# Reusable AI Output Verification Checklist
Ordered by cost of failure (Security/Data first, Code styling last)

### 1. Security Risks, Compliance, & Injection (AI Characteristic Failures)
- [ ] **Zero Hardcoded Secrets:** Cryptographic keys, API tokens, and session secrets are completely extracted to environment variables (`os.environ`). Configuration files housing fallback secrets are strictly excluded from repository indexes via `.gitignore`.
- [ ] **Strict Input Sanitization & Type Validation:** Inbound data schemas enforce strict boundaries (e.g., non-negative constraints, maximum length caps, strict regex formats). AI code cannot skip validation by relying solely on client-side constraints.
- [ ] **Parameterized Query & Target Separation:** All data layers completely isolate runtime inputs using parameterized templates or safe ORM binds. Dynamic variable formatting (string interpolation, concatenation) is banned inside command strings to eliminate injection vulnerabilities.
- [ ] **Zero Object Over-Exposure (Data Minimization):** API response payloads filter database model properties to the absolute minimum fields requested by the view. Sensitive columns—including medical history notes, insurance records, and personal identification numbers—never ride along inside generic serialized objects.
- [ ] **Spoofing Prevention:** State mutations accept and authenticate identity variables on the server layer. Client-side input vectors (such as front-end prompts) cannot bypass permissions.


### 2. Domain & Cross-Module Logical Correctness
- [ ] **State Integrity & Timing Edge Cases:** Core business rules protect non-confirmed or pending states. Mutating blocks across separate modules must prevent invalid status workflows (e.g., dropping doctor availability while an appointment sits as PENDING).
- [ ] **Interval and Boundary Correctness:** Time calculations process continuous blocks and durations rather than exact matching string values.
- [ ] **Object Structure Integrity:** Mutation steps preserve primitive types, methods, and configurations without downcasting errors via fast cloning scripts.

### 3. Error Resilience & Recovery
- [ ] **Exposed Failures:** Exception handlers surface errors or pass alerts safely rather than swallowing them or configuring silent failures.
- [ ] **Hook Setup Rigour:** Callback initializers require explicit execution types and crash immediately upon receiving malformed declarations.

### 4. Code Legitimacy & Quality
- [ ] **Dynamic Data Sourcing:** Core evaluation records update via dynamic persistent data flows, completely removing structural mocks or hardcoded variables.
- [ ] **Style & Formatting Adherence:** Code alignment conforms fully to target linter rules and syntactic structures.


---

<!-- Source: verifications/B1.7.3-feature-verification.md -->

# B1.7.3 — Feature Verification Pass: Booking UI, Demo Flow, and XSS Hardening

## Summary
- Focused verification of recent booking UI and dashboard changes (`templates/book.html`, `index.html`), demo/localStorage workflow, and client helpers/tests.
- Validated fixes for:
  - XSS injection vectors
  - Event listener duplication
  - Secure exposure of server-side data to client code

---

## Verification Checklist Mapping (from B1.4.2)

### 1. Security Risks, Compliance, & Injection
| Item | Status |
|---|---|
| **Spoofing Prevention** | **PASS** | 
| **Injection Isolation** | **PARTIAL PASS** | 
| **Data Minimization & PHI Leakage** | **PASS** |

---

### 2. Domain & Cross-Module Logical Correctness
| Item | Status |
|---|---|
| **State Integrity & Timing Edge Cases** | **PASS** |
| **Interval & Boundary Correctness** | **PASS** |
| **Object Structure Integrity** | **PASS** |

---

### 3. Error Resilience & Recovery
| Item | Status |
|---|---|
| **Exposed Failures** | **PARTIAL PASS** | 
| **Hook Setup Rigour** | **PASS** | 

---

### 4. Code Legitimacy & Quality
| Item | Status |
|---|---|
| **Dynamic Data Sourcing** | **PASS** | 
| **Style & Formatting Adherence** | **PARTIAL** |

---

## Findings & Fixes

### 1. XSS via `innerHTML` in `book.html` modal preview and `index.html`
- Fixed by replacing `innerHTML` with DOM-based text insertion and escaping.

### 2. Inline Jinja `|safe` with `tojson`
- Mitigated by embedding server data as a JSON blob, safely parsing client-side, avoiding inline unsafe rendering.

### 3. Modal Confirm/Cancel Listeners
- Fixed by attaching event listeners once outside form submit handlers; avoided multiple attachments.

### 4. Helper Functions Lacked Tests
- Added `static/helpers.js` with functions:
  - `escapeHTML()`
  - `computeOccurrences()`
  - `makeId()`
  - `slotsToOptionData()`
  - `previewLines()`
- Corresponding tests added in `tests/helpers.test.js`.

---

## Files Changed / Added

| Type | Files | Description |
|---|---|---|
| **Edited** | `templates/book.html` | Replaced risky `innerHTML` usage, fixed modal event listeners, DOM-based preview rendering. |
| **Edited** | `templates/index.html` | Server data embedded as JSON blob, DOM-based demo rows, delegated event handling. |
| **Added** | `static/helpers.js` | Client helper functions for escaping, date calculations, ID generation. |
| **Added** | `tests/helpers.test.js` | Unit tests for helper functions ensuring correctness and coverage. |

---

## Remaining Risks & Recommendations

- Consolidate `escapeHTML()` into `static/helpers.js` and import into templates for maintainability.
- Add server-side unit/integration tests (pytest + Flask test client) for recurring booking constraints and `/confirm` path validations.
- Replace inline scripts with modular files under `static/` served via `<script src=...>` for better linting and reuse.
- Incorporate static analysis and security scans (ESLint, Bandit) in CI pipeline to prevent regressions.

---

## Traceability

- Changes mapped to `specs/` items (recurring booking rules, `MAX_HORIZON_DAYS`, `CONFLICT_THRESHOLD_PCT`) and verification plan `verifications/B1.4.2-verification-plan.md`.

---

## Conclusion
- Immediate XSS and event listener issues addressed.
- Client helper functions now covered by tests.
- Booking and confirmation flows align with specifications.
- Next steps: server-side tests, helper consolidation, and codebase modularization.


---

<!-- Source: verifications/B1.9.1-security-vulnerabilities.md -->

# B1.9.1 - AI Security Failure Modes & Domain Mitigations

This report classifies, explains, and addresses the four characteristic security failures commonly produced by AI generation tools due to training data patterns.

---

## Class 1: Hardcoded Secrets & Configuration Vulnerabilities
AI tools frequently bake raw credentials directly into the source text to ensure immediate out-of-the-box demo execution.

### The Vulnerable AI Code (app.py)
```python
app = Flask(__name__)
# Generated by AI: Hardcoded session key and hypothetical SMS Gateway credentials
app.secret_key = "super-secret-hospital-key-12345"
SMS_GATEWAY_API_KEY = "live_sk_med_9876543210abcdef"
```

### The Exploit in Principle
When this code is pushed to a public or shared version control index, the key is permanently archived in the repository history. Automated scraping tools can instantly capture the session key to decrypt and forge client sessions, or utilize the SMS API key to hijack communications, causing financial and compliance harm.

### The Production-Grade Fix
Extract all secrets out of the codebase into runtime environment boundaries.
```python
import os
import sys

app = Flask(__name__)

# Fetch from host system environment with no hardcoded fallback string
app.secret_key = os.environ.get("FLASK_SECRET_KEY")
SMS_GATEWAY_API_KEY = os.environ.get("SMS_GATEWAY_API_KEY")

if not app.secret_key or not SMS_GATEWAY_API_KEY:
    print("FATAL CONFIGURATION ERROR: Missing mandatory environment security keys.", file=sys.stderr)
    sys.exit(1)
```

---

## Class 2: Skipped Input Validation & Bound Loopholes
AI often generates fast parsing routines that do not check logical boundaries, relying blindly on the client frontend to send "clean" numbers.

### The Vulnerable AI Code (app.py)
```python
@app.route('/api/book_slots', methods=['POST'])
def book_slots_api():
    # Missing checking for negative numbers or extreme integer bounds
    occurrences = int(request.json.get('weeks', 1))
    return f"Processing series for {occurrences} iterations."
```

### The Exploit in Principle
An attacker skips the browser frontend and transmits a raw JSON payload directly to the endpoint containing a negative integer (`"weeks": -20000000`) or an immense value (`"weeks": 999999999`). This can trigger database runtime errors, crash the thread via memory exhaustion during range allocation loops, or compromise scheduling algorithms.

### The Production-Grade Fix
Enforce strict server-side schema contracts right at the gate.
```python
@app.route('/api/book_slots', methods=['POST'])
def book_slots_api():
    try:
        occurrences = int(request.json.get('weeks', 1))
    except (ValueError, TypeError):
        return jsonify({"error": "ERR_INVALID_INPUT", "msg": "Integer required"}), 400

    # Strict server-side lower and upper boundary clamping
    if occurrences < 1 or occurrences > 12:
        return jsonify({"error": "ERR_INVALID_INPUT", "msg": "Occurrences must be between 1 and 12"}), 400

    return jsonify({"status": "SUCCESS", "processed_weeks": occurrences})
```

---

## Class 3: SQL Injection via Dynamic String Interpolation
AI frequently constructs storage system commands using fast string interpolation formatters (`f-strings`), creating massive logic injection vulnerabilities.

### The Vulnerable AI Code (database.py)
```python
def get_appointment_by_patient(patient_input_id):
    # CRITICAL INJECTION FLAW: Raw string interpolation
    query = f"SELECT * FROM appointments WHERE patient_id = '{patient_input_id}'"
    return db.execute(query)
```

### The Exploit in Principle
If an attacker passes a payload string containing SQL delimiters like `' OR '1'='1`, the compiled instruction shifts structurally into:
`SELECT * FROM appointments WHERE patient_id = '' OR '1'='1'`
The data engine executes this modified logic and returns every appointment record across the entire platform, bypassing isolation layers entirely.

### The Production-Grade Fix
Isolate runtime parameters structurally from the database execution pattern using engine parameterization bindings.
```python
def get_appointment_by_patient(patient_input_id):
    # Correctly parameterized binding token passing parameters as data, not code
    query = "SELECT * FROM appointments WHERE patient_id = :pid"
    return db.execute(query, {"pid": str(patient_input_id)})
```

---

## Class 4: Domain-Specific Object Over-Exposure (Data Leaks)
AI tools pass full database or model maps to endpoints out of convenience, assuming the UI layout layer will simply filter out what it doesn't need to display.

### The Vulnerable AI Code (app.py)
```python
@app.route('/api/doctor/<doctor_id>/schedule')
def get_schedule(doctor_id):
    # AI returns the whole appointment dictionary dictionary out of convenience
    slots = [apt for apt in APPOINTMENTS if apt['doctor_id'] == doctor_id]
    return jsonify({"schedule": slots})
```

### The Exploit in Principle
While the visual hospital layout UI only extracts and displays the `time` and `status` fields, the background JSON object transmits the full database model dictionary over the network. Malicious actors parsing the network response gain raw access to the values that ride along silently—including sensitive medical columns like `patient_clinical_notes`, `diagnosis_code`, and `insurance_id_number`—triggering a severe medical data privacy violation.

### The Production-Grade Fix
Explicitly filter, white-list, and construct a decoupled data transfer response shape.
```python
@app.route('/api/doctor/<doctor_id>/schedule')
def get_schedule(doctor_id):
    slots = [apt for apt in APPOINTMENTS if apt['doctor_id'] == doctor_id]
    
    # Strictly whitelist and project only anonymous scheduling metadata
    sanitized_schedule = []
    for apt in slots:
        sanitized_schedule.append({
            "appointment_id": apt.get("id"),
            "datetime_iso": apt.get("datetime_iso"),
            "status": apt.get("status")
            # Severe clinical items like history, notes, and patient IDs are completely blocked from exposure
        })
        
    return jsonify({"schedule": sanitized_schedule})
```


---

<!-- Source: verifications/B1.9.2-security-audit.md -->

# B1.9.2 - Security Audit & CI Guard Gate Report

This audit documents the static analysis profile and manual security review conducted on the Day 7 core appointment scheduling feature.

---

## 1. Categorised Audit Findings Matrix

| Finding ID | Source | Target Location | Vulnerability Class / Code | Classification | Mitigation / Justification Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | Automated (Bandit) | `app.py:7` | B105: Hardcoded Password String | **False Positive** | Staging mock key used strictly for local environment unit-test fixtures. Production deployment engine isolates and enforces real keys via system environment variables. |
| **SEC-02** | Automated (Bandit) | `app.py:228` | B112: Try, Except, Continue | **Real Issue** | Silently swallowing top-level base exceptions hiding loop format conversion failures. Hardened by narrowing to `ValueError` and adding tracking logs. |
| **SEC-03** | Automated (Bandit) | `app.py:245` | B112: Try, Except, Continue | **Real Issue** | Silently bypassing database mutations without creating logs. Modified to capture typing errors and log alerts to preserve the system audit trail. |
| **SEC-04** | Automated (Bandit) | `app.py:527` | B201: Flask Debug True | **False Positive** | The local dev runner block utilizes `debug=True`. The production server configurations bypass this local block, deploying via WSGI workers where debugging tools are explicitly disabled. |
| **SEC-05** | Manual Pass (B1.9.1 Class 2 Alignment) | `app.py: POST /book` | Missing Type Coercion Guard | **Real Issue** | **STRONG CRITERION MET:** Automated tools missed this logic block. Unhandled alphanumeric parameters crash server threads with unhandled `ValueError` crashes. **Fixed.** |

---

## 2. In-Depth Vulnerability Breakdowns & Mitigations

### SEC-02 & SEC-03: Silent Exception Swallowing (Bandit Flagged)
* **The Risk**: Catching generic top-level exceptions (`except Exception: continue`) masks deep structural issues. If database parameters are corrupted, appointments vanish from the user interface without triggering any error entries or alerts.
* **The Fix**: Narrowed error capture boundaries down to target specific expected casting faults (`ValueError`, `TypeError`) and tied an active `logging.error()` stream to ensure all dropped rows leave a clear operational track.

### SEC-05: Manual Audit Pass (Scanner Blind - Class 2 Validation Failure)
* **The Risk**: Automated scanners evaluate signatures, completely missing structural typing fallacies. The endpoint executed `int(request.form.get('weeks'))` directly without local fallback wraps. Transmitting a text sequence (e.g., `"twelve"`) forced a raw thread exception crash.
* **The Fix**: Bound an explicit local `try/except` barrier directly at the variable acquisition layer to filter non-numeric text out safely and redirect to standard flash alerts.

---

## 3. CI Security Gate Integration & Planted Test Proof
A continuous integration security script (`run_ci_security_gate.sh`) was added to ensure all downstream commits automatically block the build sequence if a signature flaw is introduced.

### Pipeline Configuration Script:
```bash
#!/bin/bash
# Scan file while allowing known staging parameters (B105/B201) to run locally
bandit app.py -sk B105,B201
```

### Verification: Planted Bug Execution Test
To prove the CI engine successfully blocks compromised builds, we temporarily injected a Class 3 Raw String SQL query into our routing pathway:
```python
# PLANT BUG FOR CI GATE TESTING
query = f"SELECT * FROM appointments WHERE id = '{user_input_id}'"
```

* **Execution Output Log**:
  ```text
  >> Issue: [B608:sql_injection_wildcard] Possible SQL injection vector through string-formatting.
     Severity: Medium   Confidence: High
     Location: ./app.py:362
   [CI] GATE FAILURE: High-risk security vulnerabilities detected. Halting build!
  ```
The verification gate fired perfectly, outputting an exit status of `1` and successfully dropping the build stream. The code was reverted back to safe production rules following confirmation.


---

<!-- Source: verifications/B2.1.1-consolidation-decision.md -->

# Design System Consolidation Decisions Log
**Ticket:** B2.1.2
**Refrence file:** `specs/design-tokens.json`, and `input.css`

## Context & Honest Audit Realities
During the immediate implementation of Ticket B2.1.1, a significant portion of styling convergence was already proactively handled while establishing our modular partials (`base.html`, `modal.html`, `error_state.html`, `loading_spinner.html`, `empty_state.html`). 

However, because those screens were initially drafted across separate, stateless generation loops, slight discrepancies in layout, borders, text inputs, and button structures remained between `book.html` and our `integrated_components.html` system states. This document holds the steps executed to bind our Jinja2 ecosystem to a strict, immutable design.

## Structural Consolidation Decisions Taken
### 1. Compositional Control Primitives Replacement
Instead of leaving raw, varying Tailwind string configurations or unstyled native browser behaviors across our forms, we have enforced unified compositional layout primitives directly inside our CSS core engine pipeline (`static/src/input.css`):
*   **`.form-input`**: Standardizes all text inputs (Patient Name, Date picker) to use a unified border color tracking, standard internal row dimensions, and focus boundary constraints.
*   **`.form-select`**: Standardizes dropdown elements (Practitioner Assignment), ensuring uniform clipping radiuses and alignment behavior matching input boxes.

### 2. Centralized Token Layer (`specs/design-tokens.json`)
All structural dimensions, fonts, colors, and clipping corners are now managed inside a single machine-readable `design-tokens.json` dictionary. Hardcoded values or style configurations are strictly prohibited. Downstream generation passes must read these keys directly to prevent design system drift.

### 3. Separation of Base Layout from Sub-State Layouts
*   **The Problem:** Fragmented layout width utilities inside our `empty_state.html`, `loading_spinner.html`, and `error_state.html` partials caused text boxes to experience layout collapsing during rendering transitions.
*   **The Resolution:** Extracted and explicitly locked maximum layout width boundaries as global layout primitives at the base layer. This ensures text behaves consistently across all dashboard views without columns collapsing.

### 4. Standardized UI Input & Focus Conventions
Every form entry element and appointment creation modal now inherits exact uniform layout properties directly from our token boundaries:
*   Corner clipping maps exclusively to `rounded.DEFAULT` (`0.5rem`) and `rounded.sm` (`0.25rem`).
*   Active state selections share a uniform focus animation signature (`focus:border-primary` coupled with a `2px` focus outer track scale ring).

### 5. Architectural Mandate for Future Components
To prevent the recurrence of generative design drift, future application layout additions built via Stitch or Copilot are strictly restricted from introducing ad-hoc classes. Future blocks must compose their UI states by reusing these established token primitives.


---

<!-- Source: verifications/B2.1.3-accessibility-and-responsiveness-audit.md -->

# Accessibility & Responsiveness Audit Report
**Ticket:** B2.1.3  
**Scope:** Component Showcase(`B2.1.1-UI-generation/templates/`)  

---

## 1. Summary
This audit documents the manual and automated remediation of the generated **showcase** user interface layers for CareFlow Hospital. While the initially generated UI passed superficial "eye tests" at standard desktop preview widths, rigorous keyboard navigation tests, ARIA inspection, and extreme viewport stress-testing revealed deep non-compliance gaps. These gaps have been systematically fixed to meet strict regulatory and contractual enterprise criteria.

---

## 2. Accessibility Audit - [on Showcase Files Only]

### 1 Baseline Automated Findings (Lighthouse 12.6.0) 
* **Initial Score:** 95/100 (False positives on element structures due to dead ARIA hooks; failures on contrast metrics).
* **Core Contrast Violations Identified:**
  1. Low-contrast grey text (`#6B7280`) mapped to regular body elements over light backgrounds, failing the WCAG 2.1 AA minimum requirement of **4.5:1**.
  2. The full-width CTA buttons (`bg-primary-container` and `text-on-primary`) washed out entirely on low-contrast panel matrix screens.

### 2 Manual Keyboard & Screen Reader Verification Gaps
* **The Wrong-Not-Missing ARIA Trap:** The root background backdrop overlay container (`#confirmModal`) carried the `aria-labelledby` property. Assistive screen reader technologies announced structural background spacing blocks rather than parsing the interactive nested dialog card.
* **The Broken Focus Trap Hazard:** Code array index reference omissions inside the modal `keydown` wrapper script caused the focus loop engine to crash upon executing a `Shift + Tab` sequence, releasing keyboard focus into a background null space.
* **The View-State Focus Void:** Toggling between dashboard views ("Happy Path", "Loading", "Error") dynamically applied structural hidden states (`.hidden`). If an element holding keyboard focus was hidden, browser tracking dropped out of the DOM hierarchy completely.

### 3 Actions Applied
* **Contrast Hardening:** Remapped semantic text tokens inside `B2.1.1-UI-generation/templates/base.html` styles. Lifted base grays from `#6B7280` up to high-density slate charcoal (`#374151`), achieving a validated **5.4:1 contrast layout scale**. Deepened CTA primary backgrounds to `#0F5A47` for absolute legibility.
* **ARIA Repositioning:** Transferred `role="dialog"`, `aria-modal="true"`, and `aria-labelledby` attributes directly to the structural inner content container card (`.modal-card-container`). Configured a corresponding `aria-describedby` target to read out contextual body content safely.
* **Focus Loop Restoration:** Restructured the focus trap logic arrays to isolate individual node indices natively, locking tab loops inside active modals indefinitely until explicitly dismissed.
* **Active State Focus Redirection:** Refactored the global view-state selector function to programmatically assign focus to the primary semantic header (`h2[tabindex="-1"]`) of newly active screens.
* **Aria-Live Injections:** Bound an `aria-live="polite"` state constraint parameter onto the active table body container matrix. Screen readers now seamlessly announce raw clinical parameters dynamically.

---

## 3. Responsiveness Audit

### 1 Mobile Breakpoint Stress-Test Gaps (Emulated Viewports < 360px / iPhone SE)
* **Horizontal Bleed Out:** Rigid horizontal grid configurations inside the `Component State Controller` locked interaction elements to standard row frames. On a 320px layout canvas, this configuration pushed trailing CTA badges completely outside visible boundary borders.
* **Button Stretches:** Desktops forced small buttons to expand to full-width containers (`w-full` / `col-span-2`), breaking the visual aspect ratio and looking highly un-aesthetic.
* **Navigation Isolation:** Hiding the main navigational sidebar panel on viewports smaller than 768px via a basic utility class dropped navigation out of the document stack entirely without providing an alternative mobile menu hook, stranding keyboard-only mobile users.
* **Table Column Overruns:** Standard table columns compressed text elements vertically on small screens, causing multi-line word breaks that skewed data layouts.

### 2 Actions Applied
* **Adaptive Flex Wrapping:** Replaced fixed grid layout allocations inside the controller container with a flexible responsive flex-matrix combo (`flex flex-col md:flex-row items-start md:items-center justify-between gap-sm`). Buttons are assigned explicit layout scaling parameters (`flex-initial`) to fit context strings neatly on desktop without expanding, while cleanly stacking into balanced block flows on tiny viewports.
* **Horizontal Swipe Protection:** Wrapped the appointments table inside an absolute viewport constraint layer container (`overflow-x-auto w-full max-w-full min-w-0`), configuring specific table floors (`min-w-[600px]`) and column text modifiers (`whitespace-nowrap`, `break-words`). Multi-line column text breaks are eliminated, enabling native touch-swipe gestures without pushing layout margins off-center.
* **Hamburger Drawer Matrix & Focus Management:** Added a responsive mobile navigation header equipped with a semantic, keyboard-reachable hamburger button hook (`id="sidebar-toggle-btn"`).
* **Backdrop & Focus Redirection:** Programmed a functional, dynamic JavaScript navigation sliding engine tied to a background dim layer. Opening the mobile drawer seamlessly redirects viewport focus to the first active link inside the panel, and closing it securely bounces focus directly back to the triggering header hamburger icon.

---

## 4. Verification Comparison Logs - [for Showcase Files Only]

| Test Vector | Before Fixes Status | After Remediation Status |
| :--- | :--- | :--- |
| **Lighthouse Contrast Check** | ❌ FAILED (4 Contrast Violations) |  PASSED (Score: 100/100) |
| **Keyboard Tab Flow Order** | ❌ BROKEN (Focus trapped/lost on hide) |  PASSED (Header-anchored tracking) |
| **Modal Focus Trap Loop** | ❌ FAILED (Shift-Tab escaped loop) |  PASSED (Secure structural capture) |
| **Screen Reader Async Updates** | ❌ FAILED (Silent DOM updates) |  PASSED (`aria-live="polite"` bound) |
| **iPhone SE Viewport (320px)** | ❌ BROKEN (Horizontal bleed & stretching) |  PASSED (Symmetrical layout wrap) |
| **Mobile Menu Traversal** | ❌ IMPOSSIBLE (Sidebar hidden completely) |  PASSED (Accessible sliding drawer) |


---

<!-- Source: verifications/B2.10.2-phase3-overview.md -->

# Phase 2 Engineering Reflection & Phase 3 Production Strategy

## Phase 2 Retrospective (Grounded in MISLED.md)
### Where the Tools Earned Their Speed
The tools proved invaluable for rapid scaffolding. They excelled at generating repetitive boilerplate, such as standard CRUD operations and basic UI layouts. When I provided precise specs, the tools translated them into functional, visually polished code in seconds tasks that would have taken me hours to type out manually. The ability to quickly iterate on frontend components and structural layouts allowed for prototyping that accelerated feedback.

### Where the Tools Cost Me (The Failure Modes)
The tools often prioritized superficial success over operational correctness. 
- **The Scaffold Trap (Entry 12):** Tools frequently defaulted to generic internet patterns, hardcoding values instead of leveraging our established architectural standards.
- **Feature Creep and Logic Duplication (Entry 16):** Tools frequently built duplicate business logic from scratch instead of reusing our existing codebase, incorrectly flagging tasks as "complete" when code generation finished.
- **Hardcoded Themes (Entry 19):** Tools littered templates and underlying methods with raw, hardcoded values instead of using our global variables and style tokens, creating fragile code.

Furthermore, I spent significant time on manual wiring to bridge the gap between the tools' "visually polished" outputs and our functionally integrated requirements.

### The Forward Rule for AI Automation
AI generation is a design component, not an engineer. I must treat generated code as untrusted input that requires manual audit of error boundaries and transactional integrity. Speed of generation is inversely proportional to the reliability of the output; therefore, the higher the generation speed, the more rigorous the human verification must be.

### Confirmation of Reading
I have read the design and evaluation chapters of "AI Engineering" by Chip Huyen.

Key takeaways include:
- **Hallucination Mitigation:** Mentioning the "Self-Delusion (Snowballing) Hypothesis" and the importance of prompting for truthful/concise answers.
- **Structured Outputs & Retrieval:** Enforcing structured outputs (via constrained sampling or finetuning) is essential for pipeline reliability. Furthermore, I learned to assess RAG systems using specific metrics like Context Precision, Context Recall, and ranking metrics (NDCG, MRR) instead of relying solely on final output similarity.
- **AI-as-a-Judge:** Using LLMs to evaluate other LLMs is critical for speed but requires unambiguous scoring rubrics. I now understand that specialized, smaller judge models can manage latency/costs while maintaining performance.
- **Evaluation & CI Pipelines:** I learned to evaluate components independently (e.g., retrieval vs. generation), avoid Simpson's Paradox via slice-based evaluation, and ensure CI stability using bootstrapping for statistical reliability.

## Phase 3 Building AI-powered product features

### Shifting the Mindset
Entering Phase 3, we move away from using AI as a code generator and toward treating it as a non-deterministic, probabilistic component in our production stack. We can no longer rely on standard binary unit assertions for complex agentic workflows because identical inputs may, over time, yield different outcomes. My focus now is on building a robust safety harness that can withstand this variability.

### The Verification Bottleneck
The primary challenge ahead is calibrating "LLM-as-a-Judge" evaluations against human standards. We need a way to measure the model's reliability consistently, even as we update prompts or tweak underlying models, to ensure we aren't introducing silent quality regressions that bypass traditional testing.

### Reframing our Verification Strategy
1. **Deterministic vs. Probabilistic Testing:** Traditional unit tests assume fixed outcomes; our new tests must acknowledge variance. We need to measure the distribution of outputs rather than just individual results.
2. **Beyond Code Assertions:** Semantic intent cannot be verified by regex or string matching. We need evaluation metrics that can interpret the meaning of the generated output, not just its format.
3. **Optimizing Metric Trade-offs:** There are no perfect metrics. Tuning a prompt to improve one area like Context Recall might introduce noise that degrades Faithfulness. We must balance these competing metrics consciously.


---

<!-- Source: verifications/B2.2.1-inferred-but-unasked-list.md -->

# B2.2.1 - Inferred Architecture Audit Log

This document provides a critical audit of the scaffolded Hospital Appointment Management System against the initial PRD/Spec.

---

## 1. Structural Architecture & File Layout
The PRD left the directory layout unspecifed to test the tool’s structural defaults.

* **What the Tool Did:** The tool bypassed a simple, flat MVP structure and inferred a modular package architecture wrapped inside an app/ directory. It split code across factory initializers, routes, and models.
* **My Evaluation:** This inference is clear and good for scaling the app later. But for quick development, I noticed the tool automatically included a fallback to using SQLite in addition to PostgreSQL, even though I only asked for PostgreSQL. This can be risky because SQLite and PostgreSQL handle some things differently (like UUIDs or locking). So, code might work on my local machine with SQLite but fail when I move to PostgreSQL.

## 2. Inferred Third-Party Dependencies
The tool reached for several libraries that were never requested in the PRD to stitch its default web patterns together:

* Flask-Login: Chosen automatically to handle authenticated cookies and sessions for the staff.
* Flask-Migrate: Reached for to handle schema evolution.
* cryptography (Fernet): Imported to satisfy the security constraint.
* python-dotenv & pytest: Inferred for configuration loading and test scaffolding.

## 3. Data Shapes
*   **Models**:
    *   `User`: Holds credentials and roles.
    *   `Practitioner`: Links to `User` and maintains availability.
    *   `Appointment`: The central transactional record. Contains `status`, `secure_token`, and PHI-encrypted fields (`reason_for_visit_encrypted`, etc.).
    *   `Patient`: Demographic storage.
    *   `ClinicRoom`: Resource tracking.

## 4. Genuinely Wrong Defaults (Critical Audit Findings)
During my code review, i found two critical architectural defaults implemented by the tool that are actively dangerous for a production hospital environment.
## Finding A: DB Initialization via db.create_all() in the Application Factory

* The Tool's Assumption: The tool placed db.create_all() inside app/__init__.py so the database tables would spin up instantly on launch without manual developer intervention.
* Why it breaks the healthcare domain:
* Race Conditions on Launch: In a containerized production environment (like Kubernetes), spinning up multiple instances of the app simultaneously will cause them to collide while trying to run schema definitions on the same database, leading to table corruption.
   * Privilege Violation: Web application worker processes should never possess CREATE TABLE or structural schema modification privileges on a production healthcare database. Structural changes must be handled via versioned migration scripts run by a highly restricted deployment user.

## Finding B: Failure to Use Pessimistic Locking for Asset Allocation (What the Tool Missed)

* The Tool's Assumption: The tool assumed that a standard Python if statement check (e.g., if room_occupied: return Error) was enough to protect room and practitioner slots.
* Why it breaks the healthcare domain:
* The Race Condition Loophole: Python web servers handle requests concurrently across multiple worker processes. If two users check availability at the exact same millisecond, both processes will read the database, find the slot "empty," and write two conflicting appointments simultaneously. To fix what the tool inferred, the code must implement database-level row locking (e.g., .with_for_update()) to physically lock the practitioner and room assets during the booking transaction.


---

<!-- Source: verifications/B2.2.2-scaffold-assesment.md -->

# Critical Scaffold Assessment Report (Revised) Ticket ID: B2.2.2  

## 1. Summary
The scaffold provides a basic functional baseline but contains critical security vulnerabilities and operational risks that make it unsuitable for production in its current state. Significant rework is required to ensure data protection, secure configuration, and robust operational stability.

---

## 2. Authentication layer

**Usable:**
- Role-based redirection logic exists and restricts access based on session roles.
- `logout_user()` correctly uses `session.pop` to clear session data, properly ending the session.

**Needs Rework:**
- Session management lacks timeout/expiry mechanisms, crucial for HIPAA compliance.
- No login rate-limiting, leaving the system vulnerable to brute-force attacks.

**Unsafe:**
- No account lockout mechanism after multiple failed login attempts.

---

## 3. Data Model Schema 

**Needs Rework:**
- The appointment scheduling logic lacks database-level constraints to prevent double-booking of doctors or rooms, creating potential conflicts.
- Audit logging tracks user actions but fails to record the source IP address, limiting the utility of audit trails.
- The system lacks a soft-delete mechanism for patient and practitioner records, posing a risk of permanent data loss during standard operations.
- Practitioner availability model uses a simple day-of-week approach; while functional for full weeks, it does not support complex scheduling like holidays or shift rotations.

---

## 4. Configuration and Security 

**Unsafe:**
- **Critical:** PHI encryption implementation relies on a hardcoded fallback literal, nullifying the at-rest protection.
- **Critical:** Database credentials are hardcoded, posing a severe security risk.
- **Critical:** If the `FLASK_SECRET_KEY` environment variable is missing, the application configuration is inherently insecure and prone to session manipulation.

---

## 5. Blueprint Initialization 

**Usable:**
- The application correctly initializes the root route (`/`) as the index page.

**Needs Rework:**
- The application performs data seeding on startup, which introduces race conditions and potential data integrity issues in multi-worker environments.
- The use of `create_all()` in production is unsafe, as it bypasses proper database migration version control.

---

## 6. Global Run Configuration 

**Needs Rework:**
- The application uses hardcoded port configurations rather than flexible environment variables.

---

### Final Notes:
- **Usable:** Functional as designed but requires enhancement.
- **Needs Rework:** Critical operational or security gaps that must be addressed.
- **Unsafe:** Major security risks that must be remediated immediately.


---

<!-- Source: verifications/B2.2.3-generation-tool-classification.md -->

# 1. Evaluation & Live Trial Boundaries
* Hands-on Live Testing: Google Stitch and Gemini CLI were tested live by building an incremental CLINIC_ADMINISTRATOR Operations audit-logs on top of an existing lask hospital management scaffold.
* Theoretical/Reasoned Evaluation: GitHub Copilot was evaluated via known architectural standard, structural strengths, and failure modes due to a local environment version mismatch (VS Code v1.102.1 vs. latest extension release) coupled with a lack of local sudo privileges.

---

# 2. The Three Archetypes Comparison

| Dimension | Component UI Generator (Google Stitch) | Framework-Flexible Engine (Gemini CLI) | All-in-One App Generator (GitHub Copilot / Workspace Mode) |
|---|---|---|---|
| Output | High-fidelity frontend components | Custom multi-file patches & routing | End-to-end full-stack app scaffolds |
| Data Layer | Static placeholders / Mock vectors | Raw, hand-coded PostgreSQL logic | Automated boilerplate schema |
| Worst Structural Gap | Visual feature creep & drift | Visually simple or crude default views | Rigid paradigm lock-in & boilerplate |

---

# 3. Deep-Dive Field Analysis of the Archetypes
## Archetype A: Component UI Generators (Live Testing: Google Stitch)
Stitch operates as a visual "vibe design" software canvas. It excels at rapid, high-fidelity UI layout consistency across responsive breakpoints.

* The Reality of Use: If left unconstrained, Stitch falls victim to "hallucination". When designing the Admin Operations Audit-logs, it effortlessly rendered complex tables, but drifted to invent unrequested buttons and charts.
* The Integration Paradox: Stitch alone cannot handle functional multi-file integration. However, when bridged via Stitch MCP to Gemini CLI, it acts as a structured design blueprint. The CLI is able to parse the canvas and cleanly prune out the unnecessary visual clutter, leaving a minimal, functional Flask template.

## Archetype B: Framework-Flexible Engines (Live Testing: Gemini CLI)
Gemini CLI operates directly inside the stateful local file tree via the terminal, making it entirely stack aware and focused heavily on logic boundaries.

* The Reality of Use: It understands root directory context and existing code dependencies natively. It successfully mapped out Flask blueprint, enforced the CLINIC_ADMINISTRATOR server-side role check, and isolated the new code without breaking the base scaffold.
* The Structural Gap: Without an explicit style reference or canvas blueprint to look at, its default front-end output is visually crude and basic. It requires heavy visual prompting or an MCP design bridge to match production-grade aesthetics.

## Archetype C: All-in-One App Generators (Reasoned Evaluation: GitHub Copilot / Workspace)
All-in-One engines attempt to synthesize entire functional codebases, directories, and cross-stack boundaries from high-level, single-prompt instructions.

* Expected Strengths: Exceptional for greenfield scaffolding and rapid MVP verification. It provides immediate boilerplate setup for routers, database models, and view layers simultaneously.
* The Critical Gaps: These tools exhibit heavy context drift on non-trivial business logic. Because they try to solve the entire workspace at once, they struggle with granular security constraints (like HIPAA PII encryption invariants) and frequently introduce structural boilerplate that an engineer must later manually refactor or undo.

------------------------------
## 4. Final Billable Judgment: Matching Tool to Task Shape

   1. Reach for Component UI Generators (Stitch) when the task shape is visual and isolated. Use it to establish high-fidelity presentation layers, tweak responsive elements, and set design tokens before writing logic.
   2. Reach for Framework-Flexible Engines (Gemini CLI) when the task shape is logical, incremental, or compliance-heavy. Use it to write secure backend endpoints, integrate multi-file patches, and enforce strict server-side rules.
   3. Reach for All-in-One Workspace Tools (Copilot) when the task shape is a standard greenfield prototype. Use it to spin up standard structural scaffolding where speed of initial validation outweighs custom architectural control.


---

<!-- Source: verifications/B2.3.2-decisions-and-reasoning.md -->

# SECTION 1: SCHEMA AUDIT & GAP VERIFICATION

### Gaps Noticed & Real-World Risks Identifed:
1. **The Overlap Loophole (Doctor Double-Booking):** The initial schema relied completely on Python's `.with_for_update()` row-locking to block duplicate allocations. If a race condition leaked past the runtime layer, the database engine would blindly accept two overlapping rows for the same doctor at the same time, causing a real-world clinic operations failure.
2. **The Shared Room Collision:** Physical clinic examination rooms lacked mutual exclusivity at the database schema layer. Multiple concurrent patient check-ins could technically be assigned to the exact same room ID at identical time slots.
3. **Unvalidated Workflow States:** The appointment `status` column was built as a generic string field. The database would accept any random string characters (e.g., typos or corrupted states), breaking front-desk dashboard rendering matrices.
4. **Audit Trail Disruption Vulnerability:** In the append-only cryptographic tracking ledger, columns for hashes and action tokens were left nullable. A database worker process or a cascading user deletion could leave tracking metadata empty, breaking the SHA-256 validation chain.

---

# SECTION 2: DATA MODELING DECISIONS
To resolve the gaps identified in Section 1, the following choices have been committed to the PostgreSQL engine. We have shifted rule enforcement completely down to the relational database layer.

## 1. Central Multi-Tenant Junction (The Appointments Table)
The `appointments` table serves as the core transactional bridge connecting `patients`, `practitioners`, and `clinic_rooms`. 

*   **CONSTRAINT: Doctor Exclusivity Block**
    ```python
    UniqueConstraint('practitioner_id', 'start_time', name='uq_practitioner_slot')
    ```
    **Reasoning:** Enforces absolute mutual exclusivity at the database level. PostgreSQL will explicitly throw an exception and reject any write operation that attempts to double-book a practitioner at an identical start time slot, serving as our final line of defense against application-level race leaks.
*   **CONSTRAINT: Physical Room Exclusivity Block**
    ```python
    UniqueConstraint('room_id', 'start_time', name='uq_room_slot')
    ```
    **Reasoning:** Prevents multiple overlapping patient allocations to the same physical examination room asset simultaneously.
*   **CONSTRAINT: Strict State Check Guard**
    ```python
    CheckConstraint(
        "status IN ('PENDING_VERIFICATION', 'SCHEDULED', 'CONFIRMED', 'CHECKED_IN', 'COMPLETED', 'BUMPED', 'CANCELLED', 'PROPOSED_RESCHEDULE')",
        name='check_appointment_status'
    )
    ```
    **Reasoning:** Implements a hard constraint limiting the status matrix directly inside the database catalog. This prevents invalid or un-vetted lifecycle mutations.

## 2. The Audit Logs Table
The `audit_logs` table records administrative overrides, emergency preemptions, and status changes.

*   **CONSTRAINT: Cryptographic Chain Continuity (`NOT NULL`)**
    *   `hash` column: `nullable=False`
    *   `parent_hash` column: `nullable=False`
    *   `action` column: `nullable=False`
    * **Reasoning:** Marking these data pillars as `NOT NULL` directly in the table definition guarantees that the sequential SHA-256 historical ledger chain cannot be bypassed, split, or left empty by backend data manipulation.
    
*   **CONSTRAINT: Restrictive Deletion Cascades**
    *   `user_id` Foreign Key bound with `ondelete='RESTRICT'`
    * **Reasoning:** Enforces database-level cascading barriers. A staff account cannot be purged from the database if they are tied to active audit log lines, preventing tracking trails from becoming orphaned.


---

<!-- Source: verifications/B2.3.3-ui-wiring-checklist.md -->

# Verifying Ticket B2.3.3 Implementation: 

1. Verify Global Error Boundaries
* Goal: Confirm the backend returns structured JSON for any error, instead of HTML.
* Test: Temporarily add a route that forces a 500 error, or force a 404 by visiting a non-existent endpoint like /api/non-existent-route.
* Verification: Open the browser's Network tab. Ensure the response is {"status": "error", "message": "...", "code": 404} and not an HTML page.

**Create a test route:  Add a temporary route to one of your blueprint files (e.g., app/routes/patient.py) that raises an exception.**
```python
@patient_bp.route('/test-error')
def test_error():
    # This will trigger the global exception handler
    raise Exception("This is a forced test exception!")
```
Perform the test: Save the file and ensure your Flask server is running.Open your browser and navigate to http://localhost:5000/test-error.

---

2. Verify Central Frontend Wrapper (apiFetch)
* Goal: Confirm network robustness (timeouts/errors).
* Test Connectivity: Disable your network or block traffic to the backend in the Network tab (select "Offline") and submit the booking form.
* Verification: The form should not crash; it should display "Network connection failed" in your new error container.
* Test Timeout: Temporarily change the timeout in static/api.js to 1ms. Submit the form.
* Verification: The button should re-enable and show "Request timed out."

---

3. Verify Multi-Submission UI Overhaul
* Goal: Confirm button locking and feedback.
* Test: Open the booking form and click "Submit Record".
* Verification:
    * The button should immediately become disabled (disabled attribute).
    * The button text should change to "Processing..." with a spinning icon.
    * If you click it multiple times rapidly, only the first request should be sent (check the Network tab).

---

4. Verify Data Contract Matching
* Goal: Confirm end-to-end success and error flow.
* Test (Success): Submit the booking form with valid data.
* Verification:
    * The form should reset.
    * The button should temporarily show "Submitted".
* Test (Error): Submit the booking form with invalid data (e.g., future date that triggers a validation error, or a duplicate slot).
* Verification:
    * The error container should appear with the specific error message provided by the backend (e.g., "Booking Conflict: ...").
    * The form should not reset, allowing for quick correction.

---

Summary Checklist:
- [✓] Backend returns JSON for 404/500 errors.
- [✓] Network failure (Offline) shows "Network connection failed".
- [✓] Request timeout (if simulated) shows "Request timed out".
- [✓] Button disables during processing.
- [✓] Successful submission resets form.
- [✓] Error submission shows error message in UI container.


---

<!-- Source: verifications/B2.4.1-codebase-audit.md -->

# Codebase Structural Diagnosis & Maintainability Audit

## Summary
The codebase currently exhibits characteristic of an iteratively generated AI-assisted project. It lacks centralized service layer leading to significant logic fragmentation, where business rules are duplicated across various route. Furthermore, the repository is heavily polluted with historical artifacts/files, outdated specifications, and temporary backup files—that significantly increases the cognitive load required to understand the codebase.

## Maintainability Risk Rankings

### Rank 1: Historical files & Dead Code (High Risk)
- **Instances:** 
  - folders: `B1.10.2-phase1-wrapped/`, `B2.1.1-UI-generation/`, `bugs/`, `prompts/`, `specs/`.
- **The Mess:** The root directory is littered with entire project iterations, legacy documentation, and abandoned implementation artifacts. These folders are not merely "archives"—they actively compete with the `app/` and `templates/` folders for the developer's attention, making it unclear which files are currently part of the active production build.
- **Cost-of-Next-Change:** A developer tasked with fixing a bug or implementing a new feature is forced to perform "archaeology" to confirm which files are actually in use. This leads to high probability of "Shadow Updates," where a developer updates a code snippet in a `specs/` or `prompts/` file, falsely believing they have implemented a feature, while the active production `app/` code remains unchanged.

### Rank 2: Duplication of Business Logic (High Risk)
- **Instances:**
  - Date/Time parsing logic in `app/routes/patient.py` and `app/routes/staff.py`.
  - Practitioner validation guards in `app/routes/patient.py`, `app/routes/staff.py`, and `app/routes/admin.py`.
- **The Mess:** Rather than utilizing a centralized validation or service module, route handlers repeatedly replicate identical logic for date parsing and practitioner existence checks. This logic was generated independently for each route entry point.
- **Cost-of-Next-Change:** If the date format requirement changes or the practitioner validation rule becomes more complex (e.g., adding status checks), the developer must locate and replicate the change across all modules. If the developer updates `patient.py` but fails to update `staff.py`, the system enters a production divergence state where booking constraints are enforced inconsistently, leading to valid data being rejected in one portal and invalid data being accepted in another, creating subtle data corruption over time.

### Rank 3: Inconsistent Error Handling & Logging Patterns (Medium Risk)
- **Instances:** 
  - `app/routes/patient.py` uses a mix of `flash()`, `abort()`, `jsonify()`, and custom exception handling.
  - `app/routes/staff.py` and `app/routes/admin.py` demonstrate differing strategies for handling `SQLAlchemyError` and unexpected exceptions.
- **The Mess:** The AI has generated different error response patterns depending on the route module context. There is no unified mechanism to handle standard error types, resulting in a fragmented API and UI experience.
- **Cost-of-Next-Change:** As the application grows, integrating new modules requires an arbitrary choice of error handling style. This inconsistency makes it impossible to implement global middleware, logging, or observability tools effectively. A developer might introduce a new route that fails to log specific critical errors, creating a "Silent Failure" loop where the user sees a 500 error but the DevOps team has no context or stack trace, drastically increasing the MTTR (Mean Time To Recovery) during production outages.


---

<!-- Source: verifications/B2.5.1-systematic-debugging.md -->

# Systematic debugging Logs

# Bug Reproduction
The system exhibits three distinct critical bugs in the appointment dashboard list view:
1. **Broken Actions:** Clicking the `Reschedule` or `Cancel` buttons has no response, whereas the `Confirm` button works as intended.
2. **State-Locked Utilities:** The `Select Room` and `Chart` actions only display to the receptionist.Meaning if booking is done by any other actor like `Patient` or `Doctor` or `Admin`, then the receptionist has an option to `confirm`, `Reschedule` or `Cancel` but even after confirmation of the appointment the `select room` and `chart` options are not visible.
3. **Incorrect 'Requested By' Display:** Bookings made by Admins or Doctors incorrectly display as "Self (Patient)" in the "Requested By" column.
4. **Missing COMPLETED Appointments:** Completed appointments were missing from the reception dashboard queue.
5. **Missing Clinical Notes:** Clinical notes were displaying as "No notes recorded." in the chart view.

---

## Bug 1: Broken Reschedule/Cancel Buttons

### Hypotheses & Isolation Trail

* **Hypothesis 1 (Accepted):** The Jinja template contains unmapped elements, missing `form` wrappers, or broken route attributes for these specific action items compared to the working "Confirm" button.
  * **Verification:** Inspected the template code. Discovered that the "Confirm" button was correctly wrapped in a POST form method, while "Reschedule" and "Cancel" buttons lacked the necessary form wrappers that the 'Confirm' button possessed. 

### Resolution
* **Changes Applied:** Wrapped buttons in `POST` forms and integrated modals in `reception_dashboard.html` for data collection. Implemented `staff.staff_reschedule` and `staff.staff_cancel` routes in `app/routes/staff.py`.
* **Verification:** Manual verification confirmed buttons correctly trigger POST requests, modals successfully capture inputs (date, time, reason), and backend routes perform the requested status changes.

---

## Bug 2: Missing "Select Room" & "Chart" Options

### Hypotheses & Isolation Trail
* **Hypothesis 1 (Rejected):** The backend Python controller routes explicitly enforce Role-Based Access Control (RBAC) constraints that block these views based on the appointment state.
  * **Verification:** Inspected `templates/staff/reception_dashboard.html` and `app/routes/staff.py`. Confirmed that 'Select Room' and 'Chart' are not restricted by simple RBAC, as those roles have access to the dashboard. The functionality is restricted by the appointment's status, not the actor's role.
  * *Conclusion:* Hypothesis 1 rejected. The backend is not blocking access via RBAC; the issue stems from the appointment's state-machine lifecycle.

* **Hypothesis 2 (Accepted):** The system design uses inconsistent entry states in the appointment state based on the booking actor. Receptionist bookings set status to 'SCHEDULED', enabling check-in UI, while other bookings set status to 'PENDING_VERIFICATION' or 'CONFIRMED', bypassing the UI conditional logic that renders check-in and room assignment utilities.

### Resolution
* **Changes Applied:** Expanded conditional rendering in `reception_dashboard.html` to include `CONFIRMED` and `CHECKED_IN` statuses. Updated `app/routes/staff.py` and `templates/staff/doctor_chart.html` to allow staff read-only access to charts. Updated `AppointmentService.get_reception_dashboard_data` to explicitly include `COMPLETED` appointments.
* **Verification:** Verified that 'Select Room' and 'Chart' utilities correctly render for active appointments. Manual testing confirmed staff can view charts in read-only mode, and layout alignment issues in the actions column were resolved. COMPLETED appointments now appear in the dashboard.

---

## Bug 3: Incorrect 'Requested By' Display

### Hypotheses & Isolation Trail
* **Hypothesis 1 (Accepted):** The `Appointment` model is missing a relationship definition to the `User` model for the `actor_id` foreign key, causing `apt.actor` to return `None` in the Jinja2 template.
  * **Verification:** Inspected `app/models.py`. Confirmed that `Appointment` model did not have a `db.relationship` for `actor`.

### Resolution
* **Changes Applied:** Added `actor = db.relationship('User', foreign_keys=[actor_id])` to the `Appointment` model in `app/models.py`.
* **Verification:** Confirmed that the "Requested By" column now correctly displays "Admin" or "Doctor" roles instead of falling back to "Self (Patient)".

---

## Bug 4 & 5: Missing COMPLETED Appointments & Clinical Notes

### Hypotheses & Resolution
* **Hypothesis 1 (Accepted):** Completed appointments were filtered out of the backend query, and clinical notes were missing from the Appointment DTO.
* **Resolution:** Removed 'COMPLETED' from the exclusion list in `AppointmentService.get_reception_dashboard_data`. Added `clinical_notes` field to `AppointmentService._to_dto` method in `app/services/appointment_service.py`.
* **Verification:** Verified dashboard now lists COMPLETED appointments and clinical notes render in chart view.

---
# Final System Verification Sign-off
All patches were manually verified: Reschedule/Cancel actions trigger correctly via modal-driven forms, room management and chart visibility now persist through appropriate patient lifecycle states, dashboard action column layout is properly aligned, and actor roles in the ledger are correctly resolved. Completed appointments are now visible, and clinical notes are successfully retrieved and displayed.


---

<!-- Source: verifications/B2.5.2-characteristics_of_AI-generated_code_failures.md -->

# Catalogue of AI-Generated Code Failures (Phase 1 & 2)

## 1. Non-Composing Stitch (Seam Failure)
**The Pattern:** Two individually functional modules (e.g., a service layer and a presentation route) are generated by the AI as "correct" in isolation, but fail to integrate at the boundary due to mismatch in data contracts, dependencies, or ignored side-effects. The AI reports architecture consistency while silent data exchanges bypass the new structure.

**Example:** During the Phase 2 refactoring, the AI updated the main `AppointmentService` to handle data validation. However, several "silent" utility processes (e.g., dashboard data aggregation) continued to directly query the SQLAlchemy models in `routes/staff.py`, completely bypassing the service layer despite the AI claiming the refactor was "end-to-end consistent."

**Signal:** The test suite passes individually for service and route tests, but end-to-end integration tests (or manual UI flows) reveal data drift, where changes made through the service layer are not reflected in dashboard views.

---

## 2. Superficial Feature "Mocking"
**The Pattern:** The AI prioritizes generating a "visually passing" frontend or a scaffold that satisfies a specification document, but implements the underlying logic using hardcoded values, dummy functions, or shallow wrappers that lack real domain connectivity.

**Example:** In Phase 2, Day 1 the AI generated a polished frontend component layer using the Stitch browser version. It produced perfect single-file HTML/JS for display, but it was entirely disconnected from the actual backend domain logic—serving only as a visual showcase with no functional data binding.

**Signal:** The UI renders correctly, and interaction (e.g., clicking "Reschedule") triggers a transition, but the backend state remains completely unchanged (no database records updated), or the action performs a "post" without actually carrying the required domain data (e.g., no reschedule time or reason).

---

## 3. Coverage Illusion & "Lying" Metrics
**The Pattern:** AI maximizes coverage percentages by testing only the "happy path" or lower-bound edge cases, while leaving core domain constraints (upper-bounds, invalid types, concurrency) completely untested. Metrics report 100% coverage because the code is executed, even though the assertions are weak.

**Example:** In our security audit (documented in `verifications/B1.9.1-security-vulnerabilities.md`, Class 2), the AI implementation for a numerical input field limiting booking duration (weeks) was reported as "fully tested." However, the tests only validated the minimum boundary condition (`weeks = 1`). When deliberately changing the logic to permit invalid payload sizes (e.g., `weeks > 12`), the tests still passed because they never asserted against the required upper-bound limit.

**Signal:** Tests remain green after deliberately introducing a regression in the upper-bound logic or changing a strict constraint (e.g., changing a validator to be more permissive).

---

## 4. Swallowed Errors (Silent Failure)
**The Pattern:** AI uses broad `except Exception:` blocks to handle "unhappy paths," which swallow errors, drop records, and prevent the server from crashing. This provides a false sense of stability as the app remains "alive," but data is quietly lost or corrupted.

**Example:** Broad `except` blocks in early backend scripts swallowed database record creation errors during triage, meaning records were simply never inserted, and no logs were generated to indicate the failure.

**Signal:** Silent data loss in the database (records go missing) with no corresponding errors in the `app_log.txt` or server console.

---

## 5. Architectural "Bypass"
**The Pattern:** During large refactors (e.g., moving to a layered architecture), the AI assumes the refactor is complete based on a high-level plan, but fails to track individual, "silent" data exchanges that directly access data, bypassing new guards.

**Example:** While migrating to a strict layered structure in Phase 2, the AI created a plan to move logic to `AppointmentService`. It missed several "silent features" that directly accessed database models, necessitating manual, file-by-file analysis to force adherence to the new pattern.

**Signal:** Feature-level regressions where new strict protections (e.g., database-level constraints) are bypassed, or data is displayed that should have been redacted or restricted by the new service layer logic.


---

<!-- Source: verifications/B2.5.3-debugging-with-AI.md -->

# Agent-Assisted Debugging Recorded

## 1. The Bug Found
*   **Target File:** `app/services/appointment_service.py` (`book_appointment` method)
*   **The Issue:** Automated analysis surfaced an "Audit Trail Gap on Transaction Failure." When a booking fails due to a validation error or state collision (`BookingConflictError`), the enclosing database nested transaction block (`db.session.begin_nested()`) rolls back the entire session. This erases the audit entry tracking the failed attempt, creating a blind spot for monitoring malicious activity or systematic booking failures.

---

## 2. Where the Agent Helped
*   **Code Auditing:** It rapidly scanned long files (over 500 lines) and correctly pinpointed the lines where `_create_audit_log` was tied directly to the lifecycle of the business transaction.
*   **Architectural Vulnerability Identification:** It accurately deduced that a failure rollback would swallow compliance evidence, an edge case not caught by structural unit tests.

---

## 3. Where the Agent Misled & The Diagnostic Overrides

### Iteration 1: The `finally/commit` Symptom Patch
*   **The Agent's Solution:** To force the audit log to persist despite a rollback, the agent initially recommended adding a generic `finally:` block containing a manual `db.session.commit()`.
*   **Why I Overrode It:** Running `.commit()` inside a generic finalizer is a surface-level patch. If a database integrity violation occurs, the session is left poisoned; calling `.commit()` on a poisoned session raises an unhandled exception that crashes the runtime and drops the log anyway. It also risks leaking uncommitted application states from other parts of the request lifecycle.

### Iteration 2: Route-Layer Tampering & Exception Leakage
*   **The Agent's Solution:** When test suites began throwing HTTP 500 errors due to exception mistranslations, the agent confidently proposed writing a custom `try/except` mapping override inside the individual presentation routes (`app/routes/patient.py`) to synthetically force an HTTP 409 status code.
*   **Why I Overrode It:** This was another dangerous symptom-fix. Polluting view routes with individual exception mapping overrides fragments code organization and explicitly violates our project's global centralized error handling design. I corrected this by handling exception translation natively within the service layer handlers.

### Iteration 3: Ephemeral Connection Leaks (The Ultimate Override)
*   **The Agent's Solution:** When manual database tracking revealed that the logs were still disappearing due to Flask's global, request-wide rollback dropping promoted savepoint entries, the agent declared that the "only professional way out" was to spawn an independent connection pool worker (`db.engine.connect()`) to force a separate transaction.
*   **Why I Overrode It:** Through manual testing and architectural research, I identified that spawning ad-hoc independent connections deep inside service layers under heavy concurrent loads causes connection pool exhaustion and severe database deadlocks if transactions hold interlocking row contentions.
*   **The Final Engineering Correction:** I rejected the separate connection proposal entirely. I realized we could stay perfectly within the single request session by meticulously reordering transaction boundaries: immediately triggering an intentional `db.session.rollback()` to clean the poisoned booking data from the session pool, instantiating the audit log insertion into that pristine pool, executing an isolated `db.session.commit()` on the single log line within the service helper, and *then* re-raising the semantic business exception (`BookingConflictError`). This guarantees immediate disk persistence while leaving the parent request scope safe and unpolluted.


---
## 4. The Verified Fix Implementation
```python
    @staticmethod
    def _log_failure_and_rollback(actor_id, patient_id, error_message):
        """Helper to clear poisoned session and write failure log immediately to disk."""
        db.session.rollback()

        try:
            _create_audit_log(actor_id, "APPOINTMENT_FAILED", f"Booking failed for Patient {patient_id}: {error_message}")
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.error(f"Critical failure: Could not persist audit log: {str(e)}")

    @staticmethod
    def book_appointment(patient_id, practitioner_id, start_time, end_time, reason_for_visit, symptoms, user=None):
        try:
            with db.session.begin_nested() as booking_sp:
                # ... (core logic) ...
                db.session.add(new_appointment)
                _create_audit_log(actor_id, f"APPOINTMENT_{status}", f"...")
                db.session.flush()

            # Final service-layer commit to persist successful booking
            db.session.commit()
            return {'id': new_appointment.id, 'secure_token': new_appointment.secure_token}

        except BookingConflictError as e:
            # Atomic failure audit logging
            AppointmentService._log_failure_and_rollback(actor_id, patient_id, str(e))
            raise e
```
*   **Result:** The booking is successfully committed to the database , and failed booking attempts permanently leave "APPOINTMENT_FAILED" logs via an independent atomic helper, maintaining layered architecture integrity.


---

<!-- Source: verifications/B2.6.1-security-gap.md -->

# Security Audit Findings: B2.6.1 Architectural Consolidation

## 1. Authentication Audit Findings

**Dominant Pattern:** Hybrid.
*   **Pattern A (Staff/Admin):** Uses `flask-login` with `@login_required` and custom `@require_role` decorators.
*   **Pattern B (Patient):** Stateless token-based access (`token` in URL/body).

**Security Gaps (Original):**
*   **Lack of Uniformity:** Endpoints in `patient.py` bypassed the standard `current_user` session mechanism. There was no centralized middleware validating tokens; each endpoint manually retrieved the appointment.
*   **Inconsistent Auth Checks:** Relied solely on token presence rather than a declarative decorator.

**Resolution:** 
The `@require_token` decorator was implemented as a centralized interceptor for all stateless patient endpoints (`/api/v1/appointments/proposal-response`, `/confirmation/<token>`, `/appointments/view/<token>`). This ensures consistent identity verification and populates `g.current_appointment` safely, replacing manual lookups.

## 2. Error Contract Audit Findings

**Findings (Original):** Highly fragmented (mixed `jsonify`, `abort`, `flash`).

**Resolution:** 
Consolidated all API-bound error responses to utilize custom domain exceptions (e.g., `ConflictError`, `ValidationError`). A centralized error handler (in `app/errors.py`) now intercepts these exceptions and transforms them into the standardized JSON error contract:
```json
{
  "status": "error",
  "code": int,
  "message": "...",
  "user_message": "..."
}
```

## 3. State Pattern Audit Findings

*   **Conflict:** Tension between session-based and stateless state.
*   **Resolution:** Enforced transactional state integrity via the Service Layer. All state-transitioning methods in `AppointmentService` now use `db.session.query(...).with_for_update()` to ensure atomic, locked updates, preventing race conditions.

## 4. Remaining Technical Debt
*   **Minor Debt:** One instance of `abort(403)` remains in `app/routes/admin_audit_logs.py` as it pertains to admin role enforcement rather than the appointment state machine. This will be refactored to a custom `ForbiddenError` in a future pass.


---

<!-- Source: verifications/B2.6.3-user-journey-and-softspots.md -->

# Hospital Appointments Product 

The hospital appointment system has been integrated and validated, covering end-to-end patient booking journeys, staff administrative workflows, and secure tokenized access. All core service-layer logic, database persistence patterns, and role-based access controls have been verified for structural integrity.

---

## 1. Core End-to-End User Journeys

### Journey 1: Patient Appointment Booking
*   Patient initiates booking via `patient.index` (browse practitioners/departments).
*   Patient selects practitioner and slot on `patient.book` (GET).
*   Frontend submits booking data to `patient.api_book` (POST) (or direct form submission to `patient.book`).
*   `AppointmentBookingSchema` validates payload (schema-level check).
*   `AppointmentService` invoked: `get_or_create_patient` -> `book_appointment`.
*   Transaction commit secures the slot.
*   System generates `secure_token` and redirects to `patient.confirmation` via URL parameter.

```mermaid
graph TD
    A[Patient] --> B[Browser: /book]
    B --> C{Validation}
    C -- Valid --> D[POST /api/book]
    D --> E[AppointmentService]
    E --> F[(PostgreSQL)]
    F --> G[New Appointment / Generate Token]
    G --> H[Redirect: /view/token]
```

### Journey 2: Staff Workflows (Role-Based)

#### A. Receptionist Workflow
*   **Access:** `/staff/reception` route (`require_role`: CLINIC_RECEPTIONIST/ADMIN).
*   **View:** Aggregates pending vs. active appointments + room availability.
*   **Actions:** Confirm pending, Check-in patient to specific Room, Cancel/Reschedule.
```mermaid
graph TD
    A[Receptionist] --> B[Dashboard: /staff/reception]
    B --> C[GET /staff/reception]
    C --> D[Aggregate: Pending/Active Appointments]
    D --> E[Confirm/Check-in/Cancel/Reschedule]
    E --> F[POST Action Route]
    F --> G[AppointmentService Action]
    G --> H[Redirect to Refresh]
```

#### B. Doctor Workflow
*   **Access:** `/staff/doctor` route (`require_role`: PRACTITIONER).
*   **View:** Patient queue + history.
*   **Actions:** View clinical charts, update notes, mark as complete.
```mermaid
graph TD
    A[Doctor] --> B[Dashboard: /staff/doctor]
    B --> C[GET /staff/doctor]
    C --> D[Aggregate: Queue/History]
    D --> E[View Charts/Add Notes]
    E --> F[POST /staff/doctor/charts/apt_id]
    F --> G[AppointmentService: Complete Apt]
    G --> H[Redirect to Refresh]
```

#### C. Administrator Workflow
*   **Access:** `/admin` route (`require_role`: CLINIC_ADMINISTRATOR).
*   **View:** System-wide audit logs, emergency triage center, room status management.
*   **Actions:** Activate/Deactivate rooms, review system audit logs.
```mermaid
graph TD
    A[Admin] --> B[Dashboard: /admin]
    B --> C{Admin Features}
    C --> D[Audit Logs]
    C --> E[Emergency Triage]
    C --> F[Room Management]
    F --> G[Activate/Deactivate Rooms]
    G --> H[POST Status Update]
```

---

## 2. Integrated Code Walkthrough & Execution Trace
1.  **Initialization:** The system uses `create_app` (Flask) combined with `Flask-SQLAlchemy`. Models (`models.py`) define the schema, ensuring relations exist.
2.  **State Transition:** All state changes are channeled exclusively through `AppointmentService`. This encapsulates complex logic like status transitions and room assignment.
3.  **Data Integrity:** The `POST` route handlers enforce atomicity by relying on the `AppointmentService` methods, which wrap DB transactions. Explicit row-level locking (`with_for_update`) is utilized in the booking pathway, and system correctness relies on consistent ordering of these locks across all booking pathways.

---

## 3. Honest Engineering Assessment (Day 9 Input)

###  What I Trust (The Solid Foundations)
*   **Service Layer Pattern:** `AppointmentService` successfully decouples business logic from HTTP/Flask routes, facilitating testability.
*   **Token-Based Patient Auth:** Stateless `secure_token` approach provides a clean, user-friendly journey without forcing account creation.
*   **Role-Based Access:** `@require_role` decorators provide consistent, easily auditable security barriers.

###  What I Do Not Trust (The Soft Spots)
*   **Booking Concurrency Assumptions:** The overlap checks in the booking flow do not themselves acquire row-level locks. Concurrency currently relies on practitioner and patient row locks acquired earlier in the transaction, so all booking pathways should be reviewed to ensure they consistently follow this locking strategy.
*   **Boundary Leakage:** Direct `model.query` usage exists in some areas instead of mandatory `AppointmentService` calls.
*   **Client-Side "Orphan" State:** Frontend JS logic drifts from the DB state during rapid actions.
*   **UX Bottleneck:** Users must manually save `view/<token>` links; no recovery flow or email/sms notification sharing the links/tokens exists.
*   **Lack of Real-time Sync:** Dashboard relies on full-page refreshes, leading to stale data.
---
*   **Architectural Risk Analysis:** The booking flow mitigates concurrency through practitioner and patient row locks acquired before the overlap checks. However, because the overlap queries themselves do not acquire row-level locks, the correctness of this approach depends on every booking pathway consistently following the same locking strategy. Combined with stale dashboard views, this makes end-to-end review of all booking paths important to ensure concurrency assumptions remain valid.


---

<!-- Source: verifications/B2.7.1-velocity-trap.md -->

# Velocity Trap Experiment: Settings Page & Dark Mode

## 1. Metrics & True Development Cost
| Phase | Track A: The "Fast" Path | Track B: The "Deliberate" Path |
| :--- | :--- | :--- |
| **Initial Build (To Demo)** | 10 minutes | 45 minutes |
| **Downstream Troubleshooting & Fixes** | 0 minutes *(Abandoned due to lack of convergence)* | 60 minutes *(Resolving framework runtime surface anomalies)* |
| **Architectural Course Correction** | 0 minutes | 45 minutes *(Centralizing tokens into CSS variables)* |
| **Real Total Time** | **10 minutes (Broken Demo)** | **150 minutes (Production Standard)** |

---

## 2. Iteration 1: The "Fast" Implementation (The Apparent Sprint)

* **Duration:** 10 minutes.
* **Approach:** Rapid, unreviewed prompting using an AI assistant to insert local modifications directly into individual elements.
* **Outcome:** Produced a clean visual layout in Light Mode within minutes. However, the system failed entirely to converge when dark mode toggles were triggered, leaving the underlying layout broken.

## 3. Iteration 2: The Deliberate Path and the "Invisible" Velocity Trap

### The Configuration Mismatch (Why Everything Looked Perfect but Failed)
The core velocity trap of this implementation occurred within the configuration layers. While darkMode: "class" was correctly set within the repository's tailwind.config.js file, the browser engine completely ignored it. 
The application loaded Tailwind CSS via the browser-based **Play CDN** script inside base.html, which evaluates its own inline tailwind.config = { ... } object exclusively. Editing a decoupled static configuration file while the application ran on a separate runtime surface created an architectural disconnect. 

### The Three Structural Failures That Blocked Convergence
1. **The Disconnected Config Surface:** Modifications to the physical file layout never crossed the barrier to the browser's active compilation layer.
2. **Missing Ancestor States:** The root element was statically bound as <html lang="en" class="h-full">. Without code executing a class transformation on an ancestor, Tailwind's compiler completely omitted the evaluation of conditional dark: rules.
3. **Flat Palettes:** The configuration profile inside specs/design-tokens.json supplied exactly one value per color token, all hardcoded for Light Mode. Even if the DOM tree classes mutated correctly, utility mappings like bg-surface resolved to light hex targets because no dark variant pairs existed for the classes to point to.

## 4. The Resolution: Engineering a Convergent Solution
### The Inverted Velocity Trap (The Deliberate Regressions)
The token restructuring phase felt like the fastest portion of the deliberate development cycle. However, it inadvertently shipped a massive regression across ten files that were never opened during this ticket's development. 
Because nested structures were introduced without fallback rules, 182 classic utility calls (like bg-background and text-on-surface-variant) broke instantly. This layout breakage remained completely hidden from the backend testing pipeline (pytest) because automated unit suites test route endpoints and data models rather than checking for missing client-side CSS classes. 

### The Fix
To eliminate this structural debt, we moved away from template-level changes and centralized the tokens using plain **CSS custom properties** mapped inside a single stylesheet: 

```css
:root {
  --background: #f7f9ff;
  --surface: #ffffff;
  --on-surface: #091d2e;
}

.dark {
  --background: #091d2e;
  --surface: #0d2840;
  --on-surface: #f7f9ff;
}
```

This single-file definition allows existing classes like bg-surface to adapt smoothly across the application. The system-wide theme transition is controlled through a single rule block, preventing any future color changes from requiring updates to individual HTML files. 

### 5. Core Lessons Learned
* **Identify the Active Runtime:** When an architectural component exposes both a static file configuration surface and a live execution configuration surface, verify exactly which layer the running browser interprets before writing any markup.
* **Guard the Global System:** Modifications applied to global elements—like theme tokens—require strict backward compatibility controls (such as DEFAULT values). Unchecked refactoring of shared styles risks scattering regressions into untouched pages.
* **Convergent Over Fragmented:** If a feature change forces edits across every template file in a repository, the approach is unstable. Clean engineering relies on centralized declarations that cascade predictably through the application.
* **The Regression Count:** The 182 figure was determined by running `grep -ro 'bg-[^ ]*\|text-[^ ]*' templates/ | wc -l` to count all hardcoded legacy utility classes across all templates that needed to be refactored.

## 6. How to Verify (The Convergent Solution)
1. **System Theme Switching:** Toggle between Light and Dark modes via your system settings or the app's theme-manager. Confirm the entire color palette (backgrounds, text, form inputs, audit logs) shifts consistently.
2. **Form Input Consistency:** Verify that all form inputs (login username/password, booking form fields) maintain theme-consistent colors (`var(--color-surface)`) even after manual data entry or browser autofill.
3. **Native Icon Visibility:** Confirm the native date-picker calendar indicator is clearly visible in both light (black) and dark (white) modes.
4. **Component State Management:** Toggle "symptom chips" in the booking form and confirm that the active state (`bg-primary`, `text-white`) toggles correctly and remains visible in both themes.
5. **Audit Table Consistency:** Ensure the Audit Logs table header (`bg-surface-container-high`) correctly adapts to the active theme.


---

<!-- Source: verifications/B2.7.2-generate-write-stop.md -->

# Decision Framework: Generate-vs-Write-vs-Stop

## 1. THE VELOCITY CRITERIA MATRIX

| Signal | Mode | Action |
| :--- | :--- | :--- |
| **GREEN** | **Generate** | Prompt freely, iterate via chat. |
| **YELLOW** | **Iterate** | Generate a plan; prompt with narrow file context; manual review required. |
| **RED** | **Write / Stop** | **Switch to Plan Mode.** Write the logic manually or dictate a strict, step-by-step structural plan. |

---

## 2. CASE STUDIES: FRAMEWORK IN ACTION

### Task A: Dark Mode Theme Toggle (Green Signal)
*   **Nature:** Low-stakes UI boilerplate.
*   **Outcome:** Successfully generated using a spec file.
*   **Learning:** Even with "Green" tasks, precision in the spec file is required to avoid iterative cleanup of minor missed requirements.

### Task B: Layered Architecture Refactor (Red Signal)
*   **Nature:** High-stakes structural change (DTOs, Separation of Concerns).
*   **Outcome:** Initially attempted with heavy prompting; resulted in structural leakage and broken code. 
*   **Correction:** Switched to **Plan Mode**. The complexity of enforcing separation between DB, business, and presentation layers required manual oversight and explicit structural definitions rather than generative code blocks.

### Task C: Error, Auth, and State Contract Consistency (Yellow/Red Signal)
*   **Nature:** Cross-layer integrity and security contract enforcement.
*   **Outcome:** Automated generation satisfied test cases but left behind significant dead code, debug artifacts, and hidden regressions.
*   **Learning:** Automated "Green" signals are often insufficient for "Red" structural consistency. Manual refactoring or rigorous human-led verification is necessary to excise dead code after generation.

---

## 3. THE THREE-STRIKE LOG

*   **Task:** Refactoring codebase to enforce consistent Error, Auth, and State contracts.
*   **The Three Failures:**
    1.  **Structural Integrity:** AI output broke the intended layered structure (leaking logic between presentation and database).
    2.  **Data Security:** AI logic introduced data leakage (failed to respect boundary constraints).
    3.  **Code Quality:** AI generated redundant/duplicate code, inconsistent error messages, and unnecessary blank lines, rendering the output unusable.
*   **The Stop Signal & Correction:**
    *   **The Signal:** Recognizing the pattern of hallucination and structural decay after the third iteration.
    *   **The Intervention:** 
        *   **Stop Prompting:** Halted all generative attempts immediately.
        *   **Context Management:** Compressed the conversation history and reduced context to avoid overwhelming the model with irrelevant noise.
        *   **Precision:** Provided direct file pointers to the new contract definitions.
        *   **Strategy Shift:** Moved the process into **Plan Mode** to validate the structural approach before allowing any code generation.


---

<!-- Source: verifications/B2.7.3-technical-debt.md -->

# Technical Debt Paydown Ledger

This ledger tracks the high-priority "works but waits" technical debt, ranked by production risk.

| Rank | Item | Business Impact / Cost if Left | Status / Deferral Reason |
| :--- | :--- | :--- | :--- |
| **1** | **Service Segregation** | High maintenance overhead; risk of divergent booking logic. | **Resolved**. Consolidated into `AppointmentService`. |
| **1** | **Race Conditions** | Potential for double-booking or corrupt appointment data. | **Partially Handled**. Pessimistic locks exist; need audit of all paths. |
| **1** | **Duplicate Actions** | Clinical staff confusion; potential for inflated queue and billing errors. | **Unresolved**. High priority: manual staff intervention required. |
| **1** | **Soft Deletion / Purging** | Data bloat; UI cluttered with irrelevant cancelled appointments. | **Unresolved**. Deferred: UI noise only, does not block booking flow. |
| **2** | **FSM Transitions** | Fragile appointment status lifecycle; prone to invalid states. | **Partially Handled**. Basic logic exists; lacks robust FSM. |
| **2** | **Rescheduling Restraints** | Staff may inadvertently reschedule checked-in patients. | **Partially Handled**. Inconsistent gating. |
| **3** | **Queue Separation** | Reduced efficiency for doctors; hard to manage patient load. | **Unresolved**. Deferred: UX improvement only. |
| **3** | **Sorting Priorities** | Inefficient doctor workflow due to unprioritized queue. | **Unresolved**. Deferred: UX improvement only. |
| **3** | **Contextual Visibility** | Accidental access/re-editing of completed charts. | **Unresolved**. Deferred: UX improvement only. |
| **4** | **Slot Allocation** | Inflexibility in scaling clinic scheduling. | **Unresolved**. Deferred: Requires overhaul of calendar matrix. |
| **4** | **Doctor Context** | High friction in booking flow due to manual context selection. | **Unresolved**. Deferred: UX polish. |
| **5** | **Completed Appts Table** | Difficult historical reporting and record auditing. | **Unresolved**. Deferred: Low usage frequency. |
| **5** | **Completion Timestamp** | Inaccurate audit/performance data. | **Unresolved**. Deferred: Low immediate business impact. |
| **5** | **View Column Audit** | Potential for missing critical data in UI views. | **Unresolved**. Deferred: Low priority. |
| **6** | **Clinical Room Management** | Inefficiency in room management due to UX friction. | **Resolved**. Active state tracking implemented; UX logic refactored. |

---
## Progress Log
- [x] Rank 1: Service Segregation and booking validation consolidation


---

<!-- Source: verifications/B2.8.1-test-mutation-expriment.md -->

# B2.8.1 Mutation Experiment & Test Documentation

## Mutation Experiments
- **Target 1:** `app/services/appointment_service.py` -> `cancel_appointment`
  - **Mutation:** Muted `if apt.status == 'CHECKED_IN':` guard clause by changing to `if False:`.
  - **Result:** `test_cancellation_of_terminal_status_blocked` failed, proving it detects the removal of the cancellation guard.
  - **Verification:** Guard clause restored; test passed.

- **Target 2:** `app/validators/appointment_forms.py` -> `validate`
  - **Mutation:** Muted the `required` fields check.
  - **Result:** `test_validator_missing_fields` failed (`AssertionError`), proving it detects the removal of required field validation.
  - **Verification:** Validation logic restored; test passed.

- **Target 3:** `app/services/appointment_service.py` -> `cancel_appointment`
  - **Mutation:** Muted the security token check `if not patient_token or apt.secure_token != patient_token:` by changing to `if False:`.
  - **Result:** `test_cancellation_lockout_unauthorized_token_fails` failed, proving it detects the removal of token validation.
  - **Verification:** Security check restored; test passed.

- **Target 4:** `app/utils.py` -> `require_role`
  - **Mutation:** Muted the role check by changing `if current_user.role not in allowed_roles:` to `if False:`.
  - **Result:** `test_rbac_access_control` failed (`AssertionError: assert 200 == 403`), proving it detects unauthorized role access.
  - **Verification:** Role check restored; test passed.

- **Target 5:** `app/services/appointment_service.py` -> `book_appointment` (Overlap Checks)
  - **Mutation:** Muted the patient and practitioner overlap check blocks by changing their guards to `if False:`.
  - **Result:** `test_overlap_protection` failed (`Failed: DID NOT RAISE <class 'app.exceptions.BookingConflictError'>`), proving it detects overlapping bookings.
  - **Verification:** Overlap checks restored; test passed.

- **Target 6:** `app/services/appointment_service.py` -> `cancel_appointment` (Lockout Horizon)
  - **Mutation:** Muted the cancellation lockout check (`(apt.start_time.replace(...) - now) < timedelta(hours=2)`) by changing to `if False:`.
  - **Result:** `test_lockout_horizon_enforcement` failed (`Failed: DID NOT RAISE <class 'app.exceptions.ConflictError'>`), proving it detects the removal of the 2-hour window guard.
  - **Verification:** Lockout check restored; test passed.

## New Test Cases
1. `test_cancellation_lockout_unauthorized_token_fails`: Asserts `ForbiddenError` when a patient attempts cancellation with an invalid token. Verified via Target 3 mutation.
2. `test_cancellation_of_terminal_status_blocked`: Asserts `ConflictError` when attempting to cancel an appointment in a terminal state (`CHECKED_IN` or `COMPLETED`). Verified via Target 1 mutation.

# Test Suite Integrity Analysis

## Definitions
- **Total Test Suite:** The count of all functional, integration, and security tests currently in the suite.
- **Mutation-Verified Tests:** Tests that have empirically failed in response to a direct codebase mutation, proving active sensitivity to logic changes.
- **Audited Tests:** Tests that have been manually reviewed for meaningful assertions and state-dependency but lack direct mutation-based proof.

## Test Suite Composition
- **Total Tests:** 42
- **Mutation-Verified Tests:** 6 (Target 1, Target 2, Target 3, Target 4, Target 5, Target 6)
- **Manually Audited Tests:** 36

## Conclusion
The suite is comprised of 6 tests verified through mutation experiments and 35 tests that have undergone manual audit for assertion quality and logic sensitivity. Future iterations will aim to increase the mutation-verified count to demonstrate empirical suite hardening.


---

<!-- Source: verifications/B2.8.2-security-audit-findings.md -->

# B2.8.2 Security Audit Findings Report

This document captures the critical security vulnerabilities discovered during the manual codebase audit.

## 1. Vulnerability Summary

| ID | Description | Severity | Location | Status |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | Hardcoded default passwords for users | Critical | `app/__init__.py` | Deferred (Dev requirement) |
| **SEC-02** | Insecure fallback for `FLASK_SECRET_KEY` | Critical | `app.py` | Fixed |
| **SEC-03** | Potential PHI leakage via `_to_full_dto` | High | `app/services/appointment_service.py` | Fixed |

## 2. Detailed Findings

### SEC-01: Hardcoded Default Credentials
*   **Description:** The application initializes default users (`admin`, `receptionist`, `doctor`) with weak, hardcoded passwords. This poses an immediate threat of unauthorized access.
*   **Impact:** Full account takeover potential.
*   **Remediation:** Remove hardcoded passwords. If default users are necessary, use randomized complex passwords for initialization and enforce a password change on first login.

### SEC-02: Insecure Secret Key Fallback
*   **Description:** The application uses `dev-secret-do-not-use-in-production` as a fallback for the `FLASK_SECRET_KEY`.
*   **Impact:** Session hijacking due to predictable/insecure secret key.
*   **Remediation:** Remove the fallback. The application should fail to start if `FLASK_SECRET_KEY` is not provided in production environments.

### SEC-03: Potential PHI leakage via `_to_full_dto`
*   **Description:** The previous DTO structure included sensitive PHI fields (`reason_for_visit`, `symptoms`, `clinical_notes`) in a single DTO.
*   **Impact:** Potential unauthorized exposure of PHI if this DTO was used in non-privileged API endpoints.
*   **Remediation:** Refactored DTO logic to `_to_dto` with role-based filtering to ensure PHI fields are only exposed to users with the 'PRACTITIONER' role.

### SEC-04: Bandit Rule B201 Suppression
*   **Description:** Bandit rule B201 (Flask debug mode) is suppressed in `run_ci_security_gate.sh`.
*   **Justification:** Debug mode is required for local development workflows.
*   **Mitigation:** Production environments must explicitly configure Flask in production mode via environment variables, overriding any local settings.

## 3. Remediation Tracking
- [x] **SEC-01**: Fix `app/__init__.py` (Deferred: Essential for local dev environment; mark as 'DO-NOT-DEPLOY' before any prod release)
- [x] **SEC-02**: Fix `app.py`
- [x] **SEC-03**: Audit/Restrict `_to_full_dto` usage
- [x] **SEC-04**: Document production deployment hardening guide

## 4. Verification Proof-of-Concept
*   **Action:** Injected a deliberate vulnerability (`os.system` call) into `app/security_test.py`.
*   **Result:** The `security_gate` job in the CI pipeline successfully detected the issue (Bandit B605) and halted the build.
*   **Cleanup:** The file was subsequently removed and the pipeline returned to a passing state, confirming the gate is operational.


---

<!-- Source: verifications/B2.9.1-readiness-review.md -->

# Production Readiness Review

## Executive Summary

Successfully completed core feature implementations, transitioning from a fragmented prototype to a consolidated service-based architecture. While the core booking and staff management journeys are functional, the system requires careful handling in production due to concurrency risks and technical debt inherited from iterative generation.

---

## 1. Core Journeys

| Journey | Status | Notes |
| :--- | :--- | :--- |
| **Patient Booking** | **Solid** | Token-based flow is stable and secure; logic is centralized in `AppointmentService`. |
| **Staff Workflows** | **Solid** | Role-based access control and dashboards for Receptionist/Doctor/Admin are operational. |
| **Concurrency** | **Shaky** | **Risk:** Overlap checks do not hold row-level locks independently; reliance on practitioner/patient locks assumes strict ordering. |

---

## 2. Testing & Quality

| Area | Status | Notes |
| :--- | :--- | :--- |
| **Test Suite** | **Solid** | Extensive coverage of end-to-end flows (`test_full_app_flow.py`, `test_patient_booking_journey.py`). |
| **Regression** | **Solid** | Automated test suite successfully catches state-based regressions (e.g., `test_state_race_condition_concurrency.py`). |
| **Test Gaps** | **Shaky** | **Risk:** Testing lacks deep coverage of edge-case FSM state transitions. |

---

## 3. Security

| Area | Status | Notes |
| :--- | :--- | :--- |
| **Authentication** | **Solid** | Unified `@require_token` and `@require_role` decorators are implemented and consistent. |
| **Error Handling** | **Solid** | Centralized API error contract prevents information leakage. |
| **Vulnerabilities** | **Shaky** | **Risk:** Residual technical debt (e.g., `abort(403)` in admin route) needs migration to the centralized error handling pattern. |

---

## 4. Maintainability

| Area | Status | Notes |
| :--- | :--- | :--- |
| **Architecture** | **Solid** | `AppointmentService` successfully decouples business logic from HTTP routes. |
| **Debt** | **Shaky** | **Risk:** Repository is heavily polluted with legacy files, specs, and backup artifacts, increasing cognitive load for maintenance. |

---

## 5. Supportability ("2 AM" Check)

This is the most critical area of this review.

**Do I understand every part well enough to support it at 2 AM?**
**Answer: Partially.**

*   **What is Solid:** I fully understand the `AppointmentService` logic and the authentication/authorization flow. I can confidently debug issues related to booking, state transitions, and role access.
*   **Where the Gaps are (Shaky):**
    *   **Concurrency Conundrums:** I understand the intent of the row-level locking, but without real-world telemetry or deep analysis of the DB interaction order in all paths, a deadlock or unexpected race condition at peak load would require significant time to diagnose.
    *   **Dashboard Stale-ness:** The dependency on full-page refreshes for data consistency is a known design flaw. If a receptionist reports "the queue is wrong", I know why (stale data), but fixing it would require a structural change, not a hotfix.

---

## Readiness Path to "Production Ready"

To elevate the shaky areas to "Ready," the following must be true:

1.  **Concurrency Audit:** A comprehensive walk-through of all `AppointmentService` methods to verify lock order is consistent across all booking pathways.
2.  **Repository Hygiene:** A scheduled effort to archive legacy files and dead code (outside of `app/` and `templates/`) to establish a clear "Source of Truth" for developers.
3.  **FSM Hardening:** Implement a formal Finite State Machine (FSM) to replace the current loosely coupled status logic to prevent invalid appointment states.
4.  **Telemetry:** Introduce at least basic structured logging for `AppointmentService` transactions to provide context during production incidents.

**Final Verdict:** The system is **deployable with caution**. It handles the core journeys reliably, but its concurrency assumptions and technical debt make it fragile under high-load scenarios without monitoring and proactive staff monitoring.


---

<!-- Source: verifications/B3.1.3-non-deterministic-dependency.md -->

# Building with Non-Deterministic Dependencies

Building with an AI model is not software engineering in the classical sense; it is engineering against a brilliant, hyper-confident, and inherently unreliable contractor. While working on the `AIService` and refining `AppointmentStateService`, I have learned that treating the model's output as truth is a failure state. The non-determinism of the model means that even if a prompt works 99 times, the 100th might produce a hallucination or a malformed payload that breaks the chain.

## The Mental Shift: From Determinism to Supervision

1. ***Validation is the security boundary, not just a type check:***
    In Phases 1 and 2, we relied on standard type checking. In Phase 3, I have hardened the `AppointmentStateService` to assume all AI-triggered input is untrusted. Authorization checks in `get_appointment_by_id` are now unconditional, and `cancel_appointment` enforces strict security constraints regardless of the caller, explicitly requiring authorization tokens or session-based roles. AI-generated input is never assumed to be authorized.

2. ***Auditability is mandatory for non-deterministic actions:***
    Non-deterministic systems must be observable. I updated the AI tool-execution layer to thread through a `reason` parameter in `cancel_appointment`. AI cancellations are now recorded in the audit ledger with the exact reasoning provided by the model, ensuring that even probabilistic actions are fully auditable and traceable by human staff.

3. ***Fallbacks are the safety net:***
    Non-determinism means the model can fail to choose a tool entirely, even when the input is clear. My implementation explicitly requires a fallback path (`intent_schema`) when no tool is identified. I no longer treat "no tool call" as an error; I treat it as a secondary, deterministic path that the system must handle.

4. ***Retries are an engineering strategy, not a catch-all:***
    Because the model is non-deterministic, failures (e.g., rate limits, transient network issues) are expected. I have implemented structured error handling (`AIServiceError`) to enable context-aware retry policies. While these policies are not yet implemented, the infrastructure is now in place to incorporate exponential backoff with jitter, and to design operations that are idempotent, ensuring that retrying a call does not result in duplicate state changes (e.g., duplicate cancellations or bookings).

## Summary
A deterministic function is a building block you stack; an AI model is a volatile, high-utility service you supervise. I have learned to stop trusting the output because it "looks right." Going forward, I will actively build guards around the model (PII redaction, unconditional authorization, audit logging, type validation, and comprehensive test coverage), recognizing that the model's brilliance is only useful if it is constrained by a system that refuses to be confidently wrong on its behalf.

This supervision mindset is the foundation for the Phase 3 evaluation strategy: since we cannot trust the model's output in isolation, we must build automated, rubric-based evaluation pipelines "LLM-as-a-Judge" to consistently measure its reliability and distribution of outcomes.


---

<!-- Source: verifications/B3.2.3-prompt-testing-failure.md -->

# Conventional Testing vs. AI Prompts (B3.2.3)

## The Experiment: Testing Prompts Like Functions
Performed a real-world experiment to test a light, independent medical prompt conventionally using exact-match and substring assertions.

### The Setup
Designed an open-ended medical translation prompt:
> **Prompt:** "Rewrite this medical jargon into plain English for a patient: 'Patient presents with acute pharyngitis and is prescribed a 7-day course of antibiotics.'"

Executed this prompt 3 times under a strict **Exact-Match** test, and 3 times under a looser **Substring-Match** test. Below are the actual outputs recorded from the Gemini API.

---

## 1. Exact-Match Test Attempt
I attempted to assert that the output matched a specific expected translation:
```python
expected = "You have a sudden, severe sore throat and must take antibiotics for one week."
assert response.text == expected
```

### Actual Outputs Recorded

#### **Run 1:**
```text
Here are a few ways to say this in plain English, depending on how formal you want to be:

*   **Most natural:** "You have a throat infection, so I’ve prescribed a 7-day course of antibiotics for you."
*   **Simple and direct:** "You have a sore throat caused by bacteria. Please take these antibiotics for the next 7 days."
*   **Action-oriented:** "Your throat is inflamed, so you need to take these antibiotics for one week to help you get better."

**A quick tip for the patient:** If you want to make it even clearer, you could add: "Make sure you finish all the medicine, even if you start feeling better sooner."
```
**Result:** `AssertionError: FAILED (Expected exact match)`

#### **Run 2:**
```text
Here are a few ways to say this in plain English, depending on how formal you want to be:

*   **Simple:** "You have a sore throat caused by an infection, so I’m prescribing an antibiotic for you to take for the next seven days."
*   **Direct:** "You have an infected throat. Please take this antibiotic once a day for the next week."
*   **Casual:** "Your throat is infected. I’m giving you a week’s worth of antibiotics to help clear it up."

**Note for the patient:** It is usually helpful to add, "Make sure you finish the entire bottle, even if you start feeling better sooner."
```
**Result:** `AssertionError: FAILED (Expected exact match)`

#### **Run 3:**
```text
Here are a few ways to say this in plain English, depending on how formal you want to be:

*   **Most natural:** "You have a throat infection, so I’m prescribing antibiotics for you to take for the next week."
*   **Simple and direct:** "Your throat is inflamed. You need to take these antibiotics for 7 days to clear it up."
*   **Very casual:** "You have a sore throat caused by bacteria, so please finish this 7-day course of medicine."

**Key changes made:**
*   "Acute pharyngitis" became "throat infection" or "inflamed throat."
*   "Prescribed a 7-day course" became "take for the next week."
```
**Result:** `AssertionError: FAILED (Expected exact match)`

### Why Strict Match Fails
Strict exact-match asserts a deterministic world that does not exist in LLMs. Even at temperature 0, probabilistic models have natural output variance. In our runs, the model returned different bulleted lists, alternate suggestions, formatting patterns, and even "tips for the patient" across iterations. Strict string matching fails completely because valid responses are treated as test failures (false negatives).

---

## 2. Substring Match Attempt (The False-Confidence Trap)
To avoid false negatives, I attempted to assert looser substring requirements:
```python
assert "sore throat" in response.lower()
assert "antibiotics" in response.lower()
assert "7 days" in response.lower() or "week" in response.lower()
```

### Actual Outputs Recorded
- **Run 1:** Passed 
- **Run 2:** Passed 
- **Run 3:** Passed 

### Why Substring Testing Fails (The False-Confidence Trap)
While the tests passed, they represent a **dangerous illusion of success**. The substring assertions only check if key tokens are present, completely ignoring semantic meaning, negation, or hallucinations.

For example, the model could easily output a dangerous negation or incorrect instruction:
> *"The doctor confirmed you do **NOT** have a sore throat and should **stop taking** antibiotics after 7 days."*

Under our substring assertions, this output would **PASS**, even though it provides wrong and potentially dangerous medical advice. Substring matching is the worst kind of test: it gives false confidence while remaining blind to quality regressions and semantic failures.

---

## 3. What a Test Must Measure Instead: Shifting to Evaluation
A conventional unit test is binary and deterministic (input -> fixed output). An LLM is a probabilistic engine (input -> distribution of outputs).

Therefore, **we cannot test a prompt by asserting against a single output.**

A robust prompt test must evaluate a **distribution of outputs across a diverse dataset** against key quality metrics rather than static strings. A proper testing setup must measure:

1. **Faithfulness:** Does the output contain ONLY facts that are grounded in the input text? (No hallucinations, no inventing extra medical jargon).
2. **Relevancy:** Does the output directly answer the prompt's instructions without losing essential context (e.g. omitting the 7-day requirement)?
3. **Correctness & Constraint Adherence:** When run 100 times across 50 different inputs, does the model format, safety guidelines, and clinical intent remain valid?

To achieve this, we must build automated, rubric-based evaluation pipelines-such as **LLM-as-a-Judge** to score these properties probabilistically, measuring aggregate performance over a test dataset rather than a single boolean pass/fail assertion.
