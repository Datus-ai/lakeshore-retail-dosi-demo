const params=new URLSearchParams(location.search);
const page=params.get("page")==="report"?"report":"dashboard";
const source="../"+page+".html";
for(const link of document.querySelectorAll("[data-page]")){
  if(link.dataset.page===page)link.setAttribute("aria-current","page");
}
const frame=document.getElementById("analytics");
frame.title=page==="report"?"Seattle Market investigation report":"Lakeshore Retail board dashboard";
frame.src=source;
document.title=frame.title+" | Lakeshore Operations Portal";
