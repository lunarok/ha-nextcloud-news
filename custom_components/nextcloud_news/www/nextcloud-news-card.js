var H=globalThis,D=H.ShadowRoot&&(H.ShadyCSS===void 0||H.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,j=Symbol(),et=new WeakMap,C=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==j)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(D&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=et.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&et.set(e,t))}return t}toString(){return this.cssText}},st=r=>new C(typeof r=="string"?r:r+"",void 0,j),F=(r,...t)=>{let e=r.length===1?r[0]:t.reduce((s,i,n)=>s+(o=>{if(o._$cssResult$===!0)return o.cssText;if(typeof o=="number")return o;throw Error("Value passed to 'css' function must be a 'css' function result: "+o+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+r[n+1],r[0]);return new C(e,r,j)},it=(r,t)=>{if(D)r.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=H.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,r.appendChild(s)}},B=D?r=>r:r=>r instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return st(e)})(r):r;var{is:xt,defineProperty:At,getOwnPropertyDescriptor:St,getOwnPropertyNames:Et,getOwnPropertySymbols:Ct,getPrototypeOf:kt}=Object,L=globalThis,rt=L.trustedTypes,Nt=rt?rt.emptyScript:"",Pt=L.reactiveElementPolyfillSupport,k=(r,t)=>r,W={toAttribute(r,t){switch(t){case Boolean:r=r?Nt:null;break;case Object:case Array:r=r==null?r:JSON.stringify(r)}return r},fromAttribute(r,t){let e=r;switch(t){case Boolean:e=r!==null;break;case Number:e=r===null?null:Number(r);break;case Object:case Array:try{e=JSON.parse(r)}catch{e=null}}return e}},ot=(r,t)=>!xt(r,t),nt={attribute:!0,type:String,converter:W,reflect:!1,useDefault:!1,hasChanged:ot};Symbol.metadata??=Symbol("metadata"),L.litPropertyMetadata??=new WeakMap;var g=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=nt){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&At(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:n}=St(this.prototype,t)??{get(){return this[e]},set(o){this[e]=o}};return{get:i,set(o){let c=i?.call(this);n?.call(this,o),this.requestUpdate(t,c,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??nt}static _$Ei(){if(this.hasOwnProperty(k("elementProperties")))return;let t=kt(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(k("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(k("properties"))){let e=this.properties,s=[...Et(e),...Ct(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(B(i))}else t!==void 0&&e.push(B(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return it(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let n=(s.converter?.toAttribute!==void 0?s.converter:W).toAttribute(e,s.type);this._$Em=t,n==null?this.removeAttribute(i):this.setAttribute(i,n),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let n=s.getPropertyOptions(i),o=typeof n.converter=="function"?{fromAttribute:n.converter}:n.converter?.fromAttribute!==void 0?n.converter:W;this._$Em=i;let c=o.fromAttribute(e,n.type);this[i]=c??this._$Ej?.get(i)??c,this._$Em=null}}requestUpdate(t,e,s,i=!1,n){if(t!==void 0){let o=this.constructor;if(i===!1&&(n=this[t]),s??=o.getPropertyOptions(t),!((s.hasChanged??ot)(n,e)||s.useDefault&&s.reflect&&n===this._$Ej?.get(t)&&!this.hasAttribute(o._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:n},o){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,o??e??this[t]),n!==!0||o!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,n]of this._$Ep)this[i]=n;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,n]of s){let{wrapped:o}=n,c=this[i];o!==!0||this._$AL.has(i)||c===void 0||this.C(i,void 0,n,c)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};g.elementStyles=[],g.shadowRootOptions={mode:"open"},g[k("elementProperties")]=new Map,g[k("finalized")]=new Map,Pt?.({ReactiveElement:g}),(L.reactiveElementVersions??=[]).push("2.1.2");var Q=globalThis,at=r=>r,I=Q.trustedTypes,lt=I?I.createPolicy("lit-html",{createHTML:r=>r}):void 0,_t="$lit$",v=`lit$${Math.random().toFixed(9).slice(2)}$`,ft="?"+v,Tt=`<${ft}>`,b=document,P=()=>b.createComment(""),T=r=>r===null||typeof r!="object"&&typeof r!="function",X=Array.isArray,Ut=r=>X(r)||typeof r?.[Symbol.iterator]=="function",V=`[ 	
\f\r]`,N=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,dt=/-->/g,ct=/>/g,y=RegExp(`>|${V}(?:([^\\s"'>=/]+)(${V}*=${V}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),ht=/'/g,pt=/"/g,mt=/^(?:script|style|textarea|title)$/i,Y=r=>(t,...e)=>({_$litType$:r,strings:t,values:e}),d=Y(1),jt=Y(2),Ft=Y(3),x=Symbol.for("lit-noChange"),l=Symbol.for("lit-nothing"),ut=new WeakMap,w=b.createTreeWalker(b,129);function gt(r,t){if(!X(r)||!r.hasOwnProperty("raw"))throw Error("invalid template strings array");return lt!==void 0?lt.createHTML(t):t}var Rt=(r,t)=>{let e=r.length-1,s=[],i,n=t===2?"<svg>":t===3?"<math>":"",o=N;for(let c=0;c<e;c++){let a=r[c],p,u,h=-1,m=0;for(;m<a.length&&(o.lastIndex=m,u=o.exec(a),u!==null);)m=o.lastIndex,o===N?u[1]==="!--"?o=dt:u[1]!==void 0?o=ct:u[2]!==void 0?(mt.test(u[2])&&(i=RegExp("</"+u[2],"g")),o=y):u[3]!==void 0&&(o=y):o===y?u[0]===">"?(o=i??N,h=-1):u[1]===void 0?h=-2:(h=o.lastIndex-u[2].length,p=u[1],o=u[3]===void 0?y:u[3]==='"'?pt:ht):o===pt||o===ht?o=y:o===dt||o===ct?o=N:(o=y,i=void 0);let $=o===y&&r[c+1].startsWith("/>")?" ":"";n+=o===N?a+Tt:h>=0?(s.push(p),a.slice(0,h)+_t+a.slice(h)+v+$):a+v+(h===-2?c:$)}return[gt(r,n+(r[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},U=class r{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let n=0,o=0,c=t.length-1,a=this.parts,[p,u]=Rt(t,e);if(this.el=r.createElement(p,s),w.currentNode=this.el.content,e===2||e===3){let h=this.el.content.firstChild;h.replaceWith(...h.childNodes)}for(;(i=w.nextNode())!==null&&a.length<c;){if(i.nodeType===1){if(i.hasAttributes())for(let h of i.getAttributeNames())if(h.endsWith(_t)){let m=u[o++],$=i.getAttribute(h).split(v),O=/([.?@])?(.*)/.exec(m);a.push({type:1,index:n,name:O[2],strings:$,ctor:O[1]==="."?K:O[1]==="?"?J:O[1]==="@"?G:S}),i.removeAttribute(h)}else h.startsWith(v)&&(a.push({type:6,index:n}),i.removeAttribute(h));if(mt.test(i.tagName)){let h=i.textContent.split(v),m=h.length-1;if(m>0){i.textContent=I?I.emptyScript:"";for(let $=0;$<m;$++)i.append(h[$],P()),w.nextNode(),a.push({type:2,index:++n});i.append(h[m],P())}}}else if(i.nodeType===8)if(i.data===ft)a.push({type:2,index:n});else{let h=-1;for(;(h=i.data.indexOf(v,h+1))!==-1;)a.push({type:7,index:n}),h+=v.length-1}n++}}static createElement(t,e){let s=b.createElement("template");return s.innerHTML=t,s}};function A(r,t,e=r,s){if(t===x)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,n=T(t)?void 0:t._$litDirective$;return i?.constructor!==n&&(i?._$AO?.(!1),n===void 0?i=void 0:(i=new n(r),i._$AT(r,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=A(r,i._$AS(r,t.values),i,s)),t}var q=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??b).importNode(e,!0);w.currentNode=i;let n=w.nextNode(),o=0,c=0,a=s[0];for(;a!==void 0;){if(o===a.index){let p;a.type===2?p=new R(n,n.nextSibling,this,t):a.type===1?p=new a.ctor(n,a.name,a.strings,this,t):a.type===6&&(p=new Z(n,this,t)),this._$AV.push(p),a=s[++c]}o!==a?.index&&(n=w.nextNode(),o++)}return w.currentNode=b,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},R=class r{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=l,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=A(this,t,e),T(t)?t===l||t==null||t===""?(this._$AH!==l&&this._$AR(),this._$AH=l):t!==this._$AH&&t!==x&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Ut(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==l&&T(this._$AH)?this._$AA.nextSibling.data=t:this.T(b.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=U.createElement(gt(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let n=new q(i,this),o=n.u(this.options);n.p(e),this.T(o),this._$AH=n}}_$AC(t){let e=ut.get(t.strings);return e===void 0&&ut.set(t.strings,e=new U(t)),e}k(t){X(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let n of t)i===e.length?e.push(s=new r(this.O(P()),this.O(P()),this,this.options)):s=e[i],s._$AI(n),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=at(t).nextSibling;at(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},S=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,n){this.type=1,this._$AH=l,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=n,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=l}_$AI(t,e=this,s,i){let n=this.strings,o=!1;if(n===void 0)t=A(this,t,e,0),o=!T(t)||t!==this._$AH&&t!==x,o&&(this._$AH=t);else{let c=t,a,p;for(t=n[0],a=0;a<n.length-1;a++)p=A(this,c[s+a],e,a),p===x&&(p=this._$AH[a]),o||=!T(p)||p!==this._$AH[a],p===l?t=l:t!==l&&(t+=(p??"")+n[a+1]),this._$AH[a]=p}o&&!i&&this.j(t)}j(t){t===l?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},K=class extends S{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===l?void 0:t}},J=class extends S{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==l)}},G=class extends S{constructor(t,e,s,i,n){super(t,e,s,i,n),this.type=5}_$AI(t,e=this){if((t=A(this,t,e,0)??l)===x)return;let s=this._$AH,i=t===l&&s!==l||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,n=t!==l&&(s===l||i);i&&this.element.removeEventListener(this.name,this,s),n&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},Z=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){A(this,t)}};var Mt=Q.litHtmlPolyfillSupport;Mt?.(U,R),(Q.litHtmlVersions??=[]).push("3.3.3");var $t=(r,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let n=e?.renderBefore??null;s._$litPart$=i=new R(t.insertBefore(P(),n),n,void 0,e??{})}return i._$AI(r),i};var tt=globalThis,_=class extends g{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=$t(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return x}};_._$litElement$=!0,_.finalized=!0,tt.litElementHydrateSupport?.({LitElement:_});var Ot=tt.litElementPolyfillSupport;Ot?.({LitElement:_});(tt.litElementVersions??=[]).push("4.2.2");var Ht={en:{name:"Nextcloud News",description:"Unread articles, feeds and folders of Nextcloud News, with mark as read.",unread:"unread",starred:"starred",feeds_in_error:"feeds in error",folders:"Folders and feeds",no_folder:"Without folder",latest:"Latest articles",nothing:"Nothing to read",mark_read:"Mark as read",mark_all_read:"Mark all as read",confirm:"Confirm",cancel:"Cancel",star:"Star",unstar:"Unstar",open:"Open in Nextcloud News",loading:"Loading\u2026",no_account:"No Nextcloud News account for you: choose one in the card options.",error:"Error",just_now:"just now",entry:"Account",entry_auto:"Account of the logged-in person",title:"Title",show_folders:"Show folders and feeds",show_items:"Show the latest articles",max_items:"Number of articles",only_unread:"Only unread articles"},fr:{name:"Nextcloud News",description:"Articles non lus, flux et dossiers de Nextcloud News, avec marquer comme lu.",unread:"non lus",starred:"favoris",feeds_in_error:"flux en erreur",folders:"Dossiers et flux",no_folder:"Sans dossier",latest:"Derniers articles",nothing:"Rien \xE0 lire",mark_read:"Marquer comme lu",mark_all_read:"Tout marquer comme lu",confirm:"Confirmer",cancel:"Annuler",star:"Mettre en favori",unstar:"Retirer des favoris",open:"Ouvrir dans Nextcloud News",loading:"Chargement\u2026",no_account:"Aucun compte Nextcloud News pour vous : choisissez-en un dans les options de la carte.",error:"Erreur",just_now:"\xE0 l'instant",entry:"Compte",entry_auto:"Compte de la personne connect\xE9e",title:"Titre",show_folders:"Afficher les dossiers et flux",show_items:"Afficher les derniers articles",max_items:"Nombre d'articles",only_unread:"Seulement les articles non lus"}};function z(r){return r?.toLowerCase().startsWith("fr")?"fr":"en"}function f(r,t){return Ht[z(r)][t]}function vt(r,t,e=Date.now()){if(!t)return"";let s=Math.round((new Date(t).getTime()-e)/1e3);if(Math.abs(s)<60)return f(r,"just_now");let i=new Intl.RelativeTimeFormat(z(r),{numeric:"auto"}),n=[["day",86400],["hour",3600],["minute",60]];for(let[o,c]of n)if(Math.abs(s)>=c)return i.format(Math.round(s/c),o);return f(r,"just_now")}var yt="nextcloud_news",E=class extends _{constructor(){super(...arguments);this._open=new Set;this._loading=!1}static getConfigElement(){return document.createElement("nextcloud-news-card-editor")}static getStubConfig(){return{show_folders:!0,show_items:!0,max_items:10,only_unread:!0}}setConfig(e){if(!e)throw new Error("Invalid configuration");let s=this._config;this._config={show_folders:!0,show_items:!0,max_items:10,only_unread:!0,...e},s&&JSON.stringify(s)!==JSON.stringify(this._config)&&(this._lastUpdate=void 0,this._load())}getCardSize(){return 2+(this._config?.show_folders?3:0)+(this._config?.show_items?4:0)}_t(e){return f(this.hass?.locale?.language??this.hass?.language,e)}updated(e){if(!e.has("hass")||!this.hass)return;let i=(this._data?.unread_entity?this.hass.states[this._data.unread_entity]:void 0)?.last_updated??(this._data?this._lastUpdate:"first");i!==this._lastUpdate&&(this._lastUpdate=i,this._load())}async _load(){if(!(!this.hass||!this._config||this._loading)){this._loading=!0;try{let e={type:`${yt}/data`,max_items:this._config.show_items?this._config.max_items??10:0,only_unread:this._config.only_unread??!0};this._config.entry&&(e.entry_id=this._config.entry),this._data=await this.hass.callWS(e),this._error=void 0;let s=this._data.unread_entity?this.hass.states[this._data.unread_entity]:void 0;this._lastUpdate=s?.last_updated??this._lastUpdate}catch(e){let s=e;this._error=s.code==="no_account"?this._t("no_account"):s.message??String(e)}finally{this._loading=!1}}}async _call(e,s){!this.hass||!this._data||await this.hass.callService(yt,e,{config_entry_id:this._data.entry_id,...s})}async _confirm(){let e=this._pending;this._pending=void 0,e&&(e.kind==="all"&&await this._call("mark_read",{all:!0}),e.kind==="feed"&&await this._call("mark_read",{feed:e.id}),e.kind==="folder"&&await this._call("mark_read",{folder:e.id}))}async _markItem(e){this._data&&(this._data={...this._data,items:this._data.items.filter(s=>s.id!==e.id)}),await this._call("mark_read",{item_ids:[e.id]})}async _toggleStar(e){this._data&&(this._data={...this._data,items:this._data.items.map(s=>s.id===e.id?{...s,starred:!s.starred}:s)}),await this._call(e.starred?"unstar":"star",{item_ids:[e.id]})}_toggleFolder(e){let s=new Set(this._open);s.has(e)?s.delete(e):s.add(e),this._open=s}render(){let e=this._config;if(!e)return d``;let s=this._data;return d`
      <ha-card>
        ${this._renderHeader(s)}
        ${this._error?d`<div class="message error">${this._error}</div>`:l}
        ${!s&&!this._error?d`<div class="message">${this._t("loading")}</div>`:l}
        ${s&&this._pending?this._renderConfirm():l}
        ${s&&e.show_folders?this._renderTree(s):l}
        ${s&&e.show_items?this._renderItems(s.items):l}
      </ha-card>
    `}_renderHeader(e){let s=this._config?.title??this._t("name");return d`
      <div class="header">
        <div class="title">
          ${s}
          ${e&&e.feeds_in_error>0?d`<span class="dot" title="${e.feeds_in_error} ${this._t("feeds_in_error")}"></span>`:l}
        </div>
        ${e?d`<div class="counts">
              <a class="total" href="${e.news_url}" target="_blank" rel="noreferrer" title="${this._t("open")}"
                >${e.unread}</a
              >
              <span class="label">${this._t("unread")}</span>
              <span class="starred">★ ${e.starred}</span>
              ${e.unread>0?d`<button class="text" @click=${()=>this._pending={kind:"all"}}>
                    ${this._t("mark_all_read")}
                  </button>`:l}
            </div>`:l}
      </div>
    `}_renderConfirm(){let e=this._pending,s=z(this.hass?.locale?.language??this.hass?.language)==="fr",i=s?" : ":": ",n=this._t("mark_all_read");return e.kind==="feed"&&(n=`${this._t("mark_read")}${i}${this._feedTitle(e.id)}`),e.kind==="folder"&&(n=`${this._t("mark_read")}${i}${this._folderName(e.id)}`),d`<div class="confirm">
      <span>${n}${s?" ?":"?"}</span>
      <button class="text" @click=${()=>this._pending=void 0}>${this._t("cancel")}</button>
      <button class="primary" @click=${()=>this._confirm()}>${this._t("confirm")}</button>
    </div>`}_feedTitle(e){return[...this._data?.feeds??[],...(this._data?.folders??[]).flatMap(i=>i.feeds)].find(i=>i.id===e)?.title??String(e)}_folderName(e){return this._data?.folders.find(s=>s.id===e)?.name??String(e)}_renderTree(e){let s=Math.max(1,...e.folders.flatMap(n=>n.feeds.map(o=>o.unread)),...e.feeds.map(n=>n.unread)),i=e.folders.filter(n=>n.feeds.length>0);return d`<div class="section">
      <div class="section-title">${this._t("folders")}</div>
      ${i.map(n=>this._renderFolder(e,n,s))}
      ${e.feeds.length?d`<div class="folder">
            <div class="folder-row static"><span class="name">${this._t("no_folder")}</span></div>
            ${e.feeds.map(n=>this._renderFeed(e,n,s))}
          </div>`:l}
    </div>`}_renderFolder(e,s,i){let n=this._open.has(s.id),o=s.feeds.some(c=>c.errors>0);return d`<div class="folder">
      <div class="folder-row" @click=${()=>this._toggleFolder(s.id)}>
        <span class="chevron">${n?"\u25BE":"\u25B8"}</span>
        <span class="name">${s.name}</span>
        ${o?d`<span class="dot small"></span>`:l}
        <span class="count">${s.unread}</span>
        ${s.unread>0?d`<button
              class="icon"
              title="${this._t("mark_read")}"
              @click=${c=>{c.stopPropagation(),this._pending={kind:"folder",id:s.id}}}
            >
              ✓
            </button>`:d`<span class="icon-space"></span>`}
      </div>
      ${n?s.feeds.map(c=>this._renderFeed(e,c,i)):l}
    </div>`}_renderFeed(e,s,i){return d`<div class="feed ${s.errors>0?"in-error":""}" title="${s.last_error??""}">
      ${s.favicon?d`<img class="favicon" src="${s.favicon}" alt="" loading="lazy" />`:d`<span class="favicon"></span>`}
      <a class="name" href="${e.news_url}feed/${s.id}" target="_blank" rel="noreferrer">${s.title}</a>
      ${s.errors>0?d`<span class="warn">⚠</span>`:l}
      <span class="bar"><span style="width:${Math.round(s.unread/i*100)}%"></span></span>
      <span class="count">${s.unread}</span>
      ${s.unread>0?d`<button class="icon" title="${this._t("mark_read")}" @click=${()=>this._pending={kind:"feed",id:s.id}}>
            ✓
          </button>`:d`<span class="icon-space"></span>`}
    </div>`}_renderItems(e){let s=this.hass?.locale?.language??this.hass?.language;return d`<div class="section">
      <div class="section-title">${this._t("latest")}</div>
      ${e.length===0?d`<div class="message">${this._t("nothing")}</div>`:l}
      ${e.map(i=>d`<div class="item ${i.unread?"":"read"}">
          <div class="item-text">
            <a class="item-title" href="${i.url??"#"}" target="_blank" rel="noreferrer">${i.title}</a>
            <div class="item-meta">${i.feed??""} · ${vt(s,i.published)}</div>
          </div>
          <button
            class="icon star ${i.starred?"on":""}"
            title="${this._t(i.starred?"unstar":"star")}"
            @click=${()=>this._toggleStar(i)}
          >
            ${i.starred?"\u2605":"\u2606"}
          </button>
          ${i.unread?d`<button class="icon" title="${this._t("mark_read")}" @click=${()=>this._markItem(i)}>✓</button>`:d`<span class="icon-space"></span>`}
        </div>`)}
    </div>`}};E.properties={hass:{attribute:!1},_config:{state:!0},_data:{state:!0},_error:{state:!0},_open:{state:!0},_pending:{state:!0}},E.styles=F`
    ha-card {
      padding: 12px 16px 16px;
    }
    a {
      color: inherit;
      text-decoration: none;
    }
    a:hover {
      text-decoration: underline;
    }
    .header {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .title {
      font-size: 1.1em;
      font-weight: 500;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .counts {
      display: flex;
      align-items: baseline;
      gap: 8px;
      flex-wrap: wrap;
    }
    .total {
      font-size: 2.4em;
      font-weight: 600;
      line-height: 1.1;
      color: var(--primary-color);
    }
    .label,
    .starred,
    .item-meta,
    .section-title {
      color: var(--secondary-text-color);
    }
    .starred {
      margin-right: auto;
    }
    .dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--error-color, #db4437);
      display: inline-block;
    }
    .dot.small {
      width: 8px;
      height: 8px;
    }
    .section {
      margin-top: 12px;
    }
    .section-title {
      font-size: 0.85em;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 4px;
    }
    .folder-row,
    .feed,
    .item {
      display: flex;
      align-items: center;
      gap: 8px;
      min-height: 32px;
    }
    .folder-row {
      cursor: pointer;
      font-weight: 500;
    }
    .folder-row.static {
      cursor: default;
    }
    .feed {
      padding-left: 20px;
    }
    .name {
      flex: 1;
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .feed .name {
      flex: 0 1 45%;
    }
    .favicon {
      width: 16px;
      height: 16px;
      flex: none;
      border-radius: 3px;
    }
    .bar {
      flex: 1;
      height: 6px;
      border-radius: 3px;
      background: var(--divider-color, rgba(127, 127, 127, 0.2));
      overflow: hidden;
    }
    .bar span {
      display: block;
      height: 100%;
      background: var(--primary-color);
    }
    .in-error .bar span {
      background: var(--error-color, #db4437);
    }
    .warn {
      color: var(--error-color, #db4437);
    }
    .count {
      min-width: 2.5em;
      text-align: right;
      font-variant-numeric: tabular-nums;
    }
    .item {
      padding: 4px 0;
      border-top: 1px solid var(--divider-color, rgba(127, 127, 127, 0.2));
    }
    .item-text {
      flex: 1;
      min-width: 0;
    }
    .item-title {
      display: block;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .item.read .item-title {
      color: var(--secondary-text-color);
    }
    .item-meta {
      font-size: 0.85em;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    button {
      font: inherit;
      color: inherit;
      background: none;
      border: none;
      cursor: pointer;
      border-radius: 6px;
    }
    button.icon,
    .icon-space {
      width: 32px;
      height: 32px;
      flex: none;
    }
    button.icon:hover,
    button.text:hover {
      background: var(--secondary-background-color, rgba(127, 127, 127, 0.15));
    }
    button.text {
      color: var(--primary-color);
      padding: 4px 8px;
    }
    button.primary {
      background: var(--primary-color);
      color: var(--text-primary-color, #fff);
      padding: 4px 12px;
    }
    .star.on {
      color: var(--warning-color, #ffa600);
    }
    .confirm {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-top: 8px;
      padding: 8px;
      border-radius: 8px;
      background: var(--secondary-background-color, rgba(127, 127, 127, 0.1));
    }
    .confirm span {
      flex: 1;
    }
    .message {
      padding: 8px 0;
      color: var(--secondary-text-color);
    }
    .message.error {
      color: var(--error-color, #db4437);
    }
  `;var wt="",M=class extends _{constructor(){super(...arguments);this._label=e=>f(this.hass?.locale?.language??this.hass?.language,e.name)}setConfig(e){this._config=e}updated(){this.hass&&!this._accounts&&(this._accounts=[],this.hass.callWS({type:"nextcloud_news/accounts"}).then(e=>this._accounts=e.accounts).catch(()=>this._accounts=[]))}_schema(){let e=this.hass?.locale?.language??this.hass?.language;return[{name:"entry",selector:{select:{mode:"dropdown",options:[{value:wt,label:f(e,"entry_auto")},...(this._accounts??[]).map(i=>({value:i.entry_id,label:i.person?`${i.title} (${i.person})`:i.title}))]}}},{name:"title",selector:{text:{}}},{type:"grid",name:"",schema:[{name:"show_folders",selector:{boolean:{}}},{name:"show_items",selector:{boolean:{}}},{name:"max_items",selector:{number:{min:1,max:100,mode:"box"}}},{name:"only_unread",selector:{boolean:{}}}]}]}_changed(e){let s={...e.detail.value};s.entry||delete s.entry,s.title||delete s.title,this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:s},bubbles:!0,composed:!0}))}render(){return!this.hass||!this._config?l:d`<ha-form
      .hass=${this.hass}
      .data=${{entry:wt,show_folders:!0,show_items:!0,max_items:10,only_unread:!0,...this._config}}
      .schema=${this._schema()}
      .computeLabel=${this._label}
      @value-changed=${this._changed}
    ></ha-form>`}};M.properties={hass:{attribute:!1},_config:{state:!0},_accounts:{state:!0}};customElements.get("nextcloud-news-card")||customElements.define("nextcloud-news-card",E);customElements.get("nextcloud-news-card-editor")||customElements.define("nextcloud-news-card-editor",M);var bt=document.documentElement.lang||navigator.language;window.customCards=window.customCards??[];window.customCards.some(r=>r.type==="nextcloud-news-card")||window.customCards.push({type:"nextcloud-news-card",name:f(bt,"name"),description:f(bt,"description"),preview:!1,documentationURL:"https://github.com/lunarok/ha-nextcloud-news/blob/main/docs/en/card.md"});
