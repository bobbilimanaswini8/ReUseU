const CATEGORIES = [
  "Textbooks", "Lab Equipment", "Calculators",
  "Notes & Study Material", "Stationery", "Electronics",
  "Lab Aprons & Safety Gear", "Other"
];
const CAT_ICONS = {
  "Textbooks":"📚","Lab Equipment":"🔬","Calculators":"🔢",
  "Notes & Study Material":"📝","Stationery":"✏️","Electronics":"💻",
  "Lab Aprons & Safety Gear":"🥼","Other":"📦"
};
function condBadge(cond){const map={New:"badge-green",Good:"badge-cyan",Fair:"badge-amber"};return`<span class="badge ${map[cond]||"badge-muted"}">${escHtml(cond)}</span>`;}
function statusBadge(status){const map={"available":["badge-green","Available"],"sold":["badge-muted","Sold"],"pending-sold":["badge-amber","Pending Sold"]};const[cls,label]=map[status]||["badge-muted",status];return`<span class="badge ${cls}">${label}</span>`;}
// function renderItemCard(item,viewAs){
//   const icon=CAT_ICONS[item.category]||"📦";let actions="";
//   if(viewAs==="owner"){
//     if(item.status!=="sold"){actions+=`<button class="btn btn-outline btn-sm" onclick="openEditModal(${item.id})">✏️ Edit</button>`;
//     if(item.status==="available")actions+=`<button class="btn btn-amber btn-sm" onclick="notifySold(${item.id})">📩 Notify Sold</button>`;
//     if(item.status==="pending-sold")actions+=`<span style="font-size:0.75rem;color:var(--amber);">⏳ Awaiting admin confirmation</span>`;}
//     else actions+=`<span style="font-size:0.75rem;color:var(--text3);">✅ Item sold and closed</span>`;
//   }
//   if(viewAs==="buyer"){
//     if(item.status==="available")actions+=`<button class="btn btn-primary btn-sm" onclick="openContactModal(${item.id})">📞 Contact Seller</button>`;
//     else actions+=`<span style="font-size:0.75rem;color:var(--text3);">Not available</span>`;
//   }
//   if(viewAs==="admin")actions+=`<button class="btn btn-outline btn-sm" onclick="openAdminEditModal(${item.id})">⚙️ Manage</button>`;
//   return`<div class="item-card"><div class="item-status">${statusBadge(item.status)}</div><div class="item-cat-tag">${icon} ${escHtml(item.category)}</div><div class="item-title">${escHtml(item.name)}</div><div class="item-desc">${escHtml(item.description)}</div><div class="item-meta-row"><span class="item-price">₹${Number(item.price).toLocaleString("en-IN")}</span>${condBadge(item.cond)}</div><div class="item-seller-row">Listed by <span>${escHtml(item.seller)}</span> · ${formatDate(item.created_at)}</div><div class="item-actions">${actions}</div></div>`;
// }
// function renderItemCard(item, viewAs) {
//   const icon = CAT_ICONS[item.category] || "📦";

//   let imageHtml = "";
//   if (item.image) {
//     imageHtml = `<img src="http://127.0.0.1:5000/uploads/${item.image}" 
//                      style="width:100%; height:180px; object-fit:cover; border-radius:10px; margin-bottom:10px;">`;
//   }

//   let actions = "";

//   if (viewAs === "owner") {
//     if (item.status !== "sold") {
//       actions += `<button class="btn btn-outline btn-sm" onclick="openEditModal(${item.id})">✏️ Edit</button>`;
//       if (item.status === "available")
//         actions += `<button class="btn btn-amber btn-sm" onclick="notifySold(${item.id})">📩 Notify Sold</button>`;
//     }
//   }

//   return `
//     <div class="item-card">
//       ${imageHtml}   <!-- 🔥 THIS LINE SHOWS IMAGE -->
//       <div class="item-title">${item.name}</div>
//       <div class="item-desc">${item.description}</div>
//       <div class="item-meta-row">
//         ₹${item.price} | ${item.cond}
//       </div>
//     </div>
//   `;
// }
////function renderItemCard(item, viewAs) {
//   const icon = CAT_ICONS[item.category] || "📦";

//   let imageHtml = "";
//   if (item.image) {
//     imageHtml = `
//       <img src="http://127.0.0.1:5000/uploads/${item.image}"
//            style="width:100%; height:180px; object-fit:cover; border-radius:10px; margin-bottom:10px;">
//     `;
//   }

//   let actions = "";

//   if (viewAs === "owner") {
//     if (item.status !== "sold") {
//       actions += `<button class="btn btn-outline btn-sm" onclick="openEditModal(${item.id})">✏️ Edit</button>`;
//       if (item.status === "available")
//         actions += `<button class="btn btn-amber btn-sm" onclick="notifySold(${item.id})">📩 Notify Sold</button>`;
//     }
//   }

//   if (viewAs === "buyer") {
//     if (item.status === "available") {
//       actions += `<button class="btn btn-primary btn-sm" onclick="openContactModal(${item.id})">📞 Contact Seller</button>`;
//     }
//   }

//   if (viewAs === "admin") {
//     actions += `<button class="btn btn-outline btn-sm" onclick="openAdminEditModal(${item.id})">⚙️ Manage</button>`;
//   }

//   return `
//     <div class="item-card">
//       ${imageHtml}   <!-- 🔥 IMAGE HERE -->
//       <div class="item-status">${statusBadge(item.status)}</div>
//       <div class="item-cat-tag">${icon} ${escHtml(item.category)}</div>
//       <div class="item-title">${escHtml(item.name)}</div>
//       <div class="item-desc">${escHtml(item.description)}</div>
//       <div class="item-meta-row">
//         <span class="item-price">₹${Number(item.price).toLocaleString("en-IN")}</span>
//         ${condBadge(item.cond)}
//       </div>
//       <div class="item-seller-row">
//         Listed by <span>${escHtml(item.seller)}</span>
//       </div>
//       <div class="item-actions">${actions}</div>
//     </div>
//   `;
// }
function renderItemCard(item, viewAs) {
  const icon = CAT_ICONS[item.category] || "📦";

  // ✅ IMAGE FIX (MAIN THING)
  let imageHtml = "";
  // if (item.image && item.image !== "null") {
  if (item.image && item.image !== "null" && item.image !== "undefined") {
  imageHtml = `
      <img src="http://127.0.0.1:5000/uploads/${item.image}" 
           style="width:100%; height:180px; object-fit:cover; border-radius:10px; margin-bottom:10px;">
    `;
  }

  let actions = "";

  if (viewAs === "owner") {
    if (item.status !== "sold") {
      actions += `<button class="btn btn-outline btn-sm" onclick="openEditModal(${item.id})">✏️ Edit</button>`;
      if (item.status === "available") {
        actions += `<button class="btn btn-amber btn-sm" onclick="notifySold(${item.id})">📩 Notify Sold</button>`;
      }
    }
  }

  if (viewAs === "buyer") {
    if (item.status === "available") {
      actions += `<button class="btn btn-primary btn-sm" onclick="openContactModal(${item.id})">📞 Contact Seller</button>`;
    }
  }

  if (viewAs === "admin") {
    actions += `<button class="btn btn-outline btn-sm" onclick="openAdminEditModal(${item.id})">⚙️ Manage</button>`;
  }

  return `
    <div class="item-card">
      
      ${imageHtml}   <!-- ✅ IMAGE WILL SHOW EVERYWHERE -->

      <div class="item-status">${statusBadge(item.status)}</div>
      <div class="item-cat-tag">${icon} ${escHtml(item.category)}</div>
      <div class="item-title">${escHtml(item.name)}</div>
      <div class="item-desc">${escHtml(item.description)}</div>

      <div class="item-meta-row">
        <span class="item-price">₹${Number(item.price).toLocaleString("en-IN")}</span>
        ${condBadge(item.cond)}
      </div>

      <div class="item-seller-row">
        Listed by <span>${escHtml(item.seller)}</span>
      </div>

      <div class="item-actions">${actions}</div>
    </div>
  `;
}
console.log(item.image);
// function populateCatSelect(selectId,selected=""){
//   const sel=document.getElementById(selectId);if(!sel)return;
//   sel.innerHTML=`<option value="">— Select category —</option>`+CATEGORIES.map(c=>`<option value="${c}"${c===selected?" selected":""}>${c}</option>`).join("");
// }
function populateCatSelect(id, selected = '') {
  const select = document.getElementById(id);
  if (!select) return;

  select.innerHTML = '<option value="">— Select —</option>';

  CATEGORIES.forEach(cat => {
    const option = document.createElement("option");
    option.value = cat;
    option.textContent = cat;

    if (cat === selected) option.selected = true;

    select.appendChild(option);
  });
}