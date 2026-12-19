давай подправим. Нужно чтобы:

1. &#x20;выбор магазина и выбор вкладки (выгодные предложения, готовые сеты, поиск по названию) был по центру.
2. Также сделай ограничение в выборе адреса. Для макси можно выбрать только первый адрес, для Магнита в архангельске только второй вариант, для магнита в холмогорах только 3 и 4, для магнита в Пинеге только 5.
3. Выбор магазина и адреса работает странно, есть стрелка, которая должна открывать каталог, но она не рабочая, каталог открывается по нажатию на текст ( а должно и так и так).
4. "**Находи лучшие цены на продукты в Макси. Сравнивай стоимость и планируй покупки**  " - сделай это серого цвета.
5. Вместо "**ВЫБИРАЙ И ПОКУПАЙ**
   ## Популярные предложения
   Выбирай категорию и сравнивай стоимость товаров за единицу

   **Весь каталог**  " сделай просто банер, где по центру будет написано " Всего категорий - ", а ниже более мелким шрифтом "выберете нужную категорию для показа товаров.
6. далее идут карточки категорий, а не товаров. Они состоят из - Картинка, название категории, минимальная сумма. Карточек стоит сделать по 5 штук в строчке.

Вот код, который стоит поменять -&#x20;

\
import { useState } from 'react'\
import {\
&#x20; Search, ShoppingCart, Menu, X, ChevronRight, ChevronDown,\
&#x20; Heart, ArrowRight, Tag, Package, Home, Grid3X3,\
&#x20; Bell, Store, Building2, SlidersHorizontal\
} from 'lucide-react'\
import './App.css'\
\
type Product = {\
&#x20; id: number\
&#x20; product: string\
&#x20; category: string\
&#x20; price: number\
&#x20; price_per_unit: number\
&#x20; price_type: string\
&#x20; comparison_unit: string\
&#x20; emoji: string\
&#x20; color: string\
&#x20; discount?: number\
}\
\
const products: Product[] = [\
&#x20; {\
&#x20;   id: 1,\
&#x20;   product: 'Тунец филе в масле Щедрая бухта 185г',\
&#x20;   category: 'Рыбные консервы',\
&#x20;   price: 169.99,\
&#x20;   price_per_unit: 91.89,\
&#x20;   price_type: 'за шт.',\
&#x20;   comparison_unit: '100 г',\
&#x20;   emoji: '🐟',\
&#x20;   color: '#E9E4FF',\
&#x20;   discount: 19\
&#x20; },\
&#x20; {\
&#x20;   id: 2,\
&#x20;   product: 'Свинина тушеная Сытый боярин 338г',\
&#x20;   category: 'Мясные консервы',\
&#x20;   price: 149.99,\
&#x20;   price_per_unit: 44.37,\
&#x20;   price_type: 'за шт.',\
&#x20;   comparison_unit: '100 г',\
&#x20;   emoji: '🥫',\
&#x20;   color: '#F0EAFE',\
&#x20;   discount: 15\
&#x20; },\
&#x20; {\
&#x20;   id: 3,\
&#x20;   product: 'Макароны из твердых сортов пшеницы',\
&#x20;   category: 'Макаронные изделия',\
&#x20;   price: 79.99,\
&#x20;   price_per_unit: 16.00,\
&#x20;   price_type: 'за шт.',\
&#x20;   comparison_unit: '100 г',\
&#x20;   emoji: '🍝',\
&#x20;   color: '#F4EFFF'\
&#x20; },\
&#x20; {\
&#x20;   id: 4,\
&#x20;   product: 'Молоко питьевое 3,2%',\
&#x20;   category: 'Молочные продукты',\
&#x20;   price: 89.99,\
&#x20;   price_per_unit: 89.99,\
&#x20;   price_type: 'за шт.',\
&#x20;   comparison_unit: '1 л',\
&#x20;   emoji: '🥛',\
&#x20;   color: '#E8EDFF'\
&#x20; },\
&#x20; {\
&#x20;   id: 5,\
&#x20;   product: 'Рис длиннозерный 900г',\
&#x20;   category: 'Крупы',\
&#x20;   price: 99.99,\
&#x20;   price_per_unit: 11.11,\
&#x20;   price_type: 'за шт.',\
&#x20;   comparison_unit: '100 г',\
&#x20;   emoji: '🍚',\
&#x20;   color: '#F1EEFF'\
&#x20; },\
&#x20; {\
&#x20;   id: 6,\
&#x20;   product: 'Масло подсолнечное 1 л',\
&#x20;   category: 'Масла',\
&#x20;   price: 129.99,\
&#x20;   price_per_unit: 129.99,\
&#x20;   price_type: 'за шт.',\
&#x20;   comparison_unit: '1 л',\
&#x20;   emoji: '🫒',\
&#x20;   color: '#F5F0DC'\
&#x20; }\
]\
\
const categories = [\
&#x20; 'Все товары',\
&#x20; 'Молочные продукты',\
&#x20; 'Мясные консервы',\
&#x20; 'Рыбные консервы',\
&#x20; 'Макаронные изделия',\
&#x20; 'Крупы',\
&#x20; 'Масла'\
]\
\
function App() {\
&#x20; const [search, setSearch] = useState('')\
&#x20; const [activePage, setActivePage] = useState('Главная')\
&#x20; const [activeCategory, setActiveCategory] = useState('Все товары')\
&#x20; const [cart, setCart] = useState\<number[]>([])\
&#x20; const [favorites, setFavorites] = useState\<number[]>([])\
&#x20; const [mobileMenu, setMobileMenu] = useState(false)\
&#x20; const [sortBy, setSortBy] = useState('unit')\
&#x20; const [selectedStore, setSelectedStore] = useState('Макси — Архангельск')\
&#x20; const [selectedBuilding, setSelectedBuilding] = useState('Все магазины')\
\
&#x20; const filteredProducts = products.filter(product => {\
&#x20;   const matchesSearch = product.product\
&#x20;     .toLowerCase()\
&#x20;     .includes(search.toLowerCase())\
\
&#x20;   const matchesCategory =\
&#x20;     activeCategory === 'Все товары' ||\
&#x20;     product.category === activeCategory\
\
&#x20;   return matchesSearch && matchesCategory\
&#x20; })\
\
&#x20; const displayedProducts = [...filteredProducts].sort((a, b) => {\
&#x20;   if (activePage === 'Выгодные предложения' || sortBy === 'unit') {\
&#x20;     return a.price_per_unit - b.price_per_unit\
&#x20;   }\
\
&#x20;   if (sortBy === 'price') {\
&#x20;     return a.price - b.price\
&#x20;   }\
\
&#x20;   return a.product.localeCompare(b.product, 'ru')\
&#x20; })\
\
&#x20; const addToCart = (id: number) => {\
&#x20;   setCart(current => [...current, id])\
&#x20; }\
\
&#x20; const toggleFavorite = (id: number) => {\
&#x20;   setFavorites(current =>\
&#x20;     current.includes(id)\
&#x20;       ? current.filter(item => item !== id)\
&#x20;       : [...current, id]\
&#x20;   )\
&#x20; }\
\
&#x20; const changePage = (page: string) => {\
&#x20;   setActivePage(page)\
&#x20;   setActiveCategory('Все товары')\
&#x20;   setSearch('')\
&#x20;   setMobileMenu(false)\
&#x20; }\
\
&#x20; const cartTotal = cart.reduce(\
&#x20;   (sum, id) => sum + (products.find(p => p.id === id)?.price ?? 0),\
&#x20;   0\
&#x20; )\
\
&#x20; const featuredProduct = products[0]\
\
&#x20; return (\
&#x20;   \<div className="app">\
&#x20;     \<header className="header">\
&#x20;       \<div className="header-inner">\
&#x20;         \<button\
&#x20;           className="mobile-menu-button"\
&#x20;           onClick={() => setMobileMenu(!mobileMenu)}\
&#x20;           aria-label="Открыть меню"\
&#x20;         \>\
&#x20;           {mobileMenu ? \<X /> : \<Menu />}\
&#x20;         \</button>\
\
&#x20;         \<button className="logo" onClick={() => changePage('Главная')}>\
&#x20;           \<span className="logo-icon">P\</span>\
&#x20;           \<span className="logo-text">\
&#x20;             \<strong>Прайсми\</strong>\
&#x20;             \<small>выгодные покупки\</small>\
&#x20;           \</span>\
&#x20;         \</button>\
\
&#x20;         \<div className="search-box">\
&#x20;           \<Search size={19} />\
&#x20;           \<input\
&#x20;             type="text"\
&#x20;             placeholder="Поиск по названию товара..."\
&#x20;             value={search}\
&#x20;             onChange={e => setSearch(e.target.value)}\
&#x20;           />\
&#x20;           {search && (\
&#x20;             \<button onClick={() => setSearch('')} aria-label="Очистить поиск">\
&#x20;               \<X size={17} />\
&#x20;             \</button>\
&#x20;           )}\
&#x20;         \</div>\
\
&#x20;         \<div className="header-actions">\
&#x20;           \<button\
&#x20;             className="cart-button"\
&#x20;             onClick={() => changePage('Корзина')}\
&#x20;             aria-label="Открыть корзину"\
&#x20;           \>\
&#x20;             \<ShoppingCart size={21} />\
&#x20;             \<span>Корзина\</span>\
&#x20;             {cart.length > 0 && \<b>{cart.length}\</b>}\
&#x20;           \</button>\
&#x20;         \</div>\
&#x20;       \</div>\
\
&#x20;       \<div className="header-options">\
&#x20;         \<label className="location-select">\
&#x20;           \<Store size={30} />\
&#x20;           \<select\
&#x20;             value={selectedStore}\
&#x20;             onChange={e => setSelectedStore(e.target.value)}\
&#x20;             aria-label="Выбор магазина"\
&#x20;           \>\
&#x20;             \<option>Макси — Архангельск\</option>\
&#x20;             \<option>Магнит — Архангельск\</option>\
&#x20;             \<option>Магнит — Холмогоры\</option>\
&#x20;             \<option>Магнит — Пинега\</option>\
&#x20;           \</select>\
&#x20;           \<ChevronDown size={30} />\
&#x20;         \</label>\
\
&#x20;         \<label className="location-select">\
&#x20;           \<Building2 size={30} />\
&#x20;           \<select\
&#x20;             value={selectedBuilding}\
&#x20;             onChange={e => setSelectedBuilding(e.target.value)}\
&#x20;             aria-label="Выбор магазина"\
&#x20;           \>\
&#x20;             \<option>Урицкого 45\</option>\
&#x20;             \<option>Обводный канал 6\</option>\
&#x20;             \<option>Ломоносова 33\</option>\
&#x20;             \<option>Галушина 4\</option>\
&#x20;             \<option>Кудрина 102\</option>\
&#x20;           \</select>\
&#x20;           \<ChevronDown size={30} />\
&#x20;         \</label>\
&#x20;       \</div>\
\
&#x20;       \<nav className={\`navigation ${mobileMenu ? 'navigation-open' : ''}\`}>\
&#x20;         \<div className="navigation-inner">\
&#x20;           {[\
&#x20;             { name: 'Выгодные предложения', icon: \<Home size={17} /> },\
&#x20;             { name: 'Готовые сеты', icon: \<Grid3X3 size={17} /> },\
&#x20;             { name: 'Поиск по названию', icon: \<Tag size={17} /> }\
&#x20;           ].map(item => (\
&#x20;             \<button\
&#x20;               key={item.name}\
&#x20;               className={activePage === item.name ? 'nav-active' : ''}\
&#x20;               onClick={() => changePage(item.name)}\
&#x20;             \>\
&#x20;               {item.icon}\
&#x20;               {item.name}\
&#x20;             \</button>\
&#x20;           ))}\
&#x20;         \</div>\
&#x20;       \</nav>\
&#x20;     \</header>\
\
&#x20;     \<main className="main">\
&#x20;       {activePage === 'Корзина' ? (\
&#x20;         \<section className="content-section">\
&#x20;           \<div className="section-heading">\
&#x20;             \<div>\
&#x20;               \<span className="eyebrow">ВАШИ ПОКУПКИ\</span>\
&#x20;               \<h1>Корзина\</h1>\
&#x20;               \<p>Список товаров для вашей следующей покупки\</p>\
&#x20;             \</div>\
&#x20;           \</div>\
\
&#x20;           {cart.length === 0 ? (\
&#x20;             \<div className="empty-state">\
&#x20;               \<ShoppingCart size={45} />\
&#x20;               \<h2>Корзина пока пуста\</h2>\
&#x20;               \<p>Добавьте товары из каталога, чтобы составить список покупок.\</p>\
&#x20;               \<button className="primary-button" onClick={() => changePage('Каталог')}>\
&#x20;                 Перейти в каталог \<ArrowRight size={17} />\
&#x20;               \</button>\
&#x20;             \</div>\
&#x20;           ) : (\
&#x20;             \<div className="cart-list">\
&#x20;               {cart.map((id, index) => {\
&#x20;                 const product = products.find(p => p.id === id)!\
&#x20;                 return (\
&#x20;                   \<div className="cart-row" key={\`${id}-${index}\`}>\
&#x20;                     \<span\
&#x20;                       className="cart-emoji"\
&#x20;                       style={{ backgroundColor: product.color }}\
&#x20;                     \>\
&#x20;                       {product.emoji}\
&#x20;                     \</span>\
&#x20;                     \<div className="cart-info">\
&#x20;                       \<strong>{product.product}\</strong>\
&#x20;                       \<span>{product.price.toFixed(2)} ₽\</span>\
&#x20;                     \</div>\
&#x20;                     \<button\
&#x20;                       className="remove-button"\
&#x20;                       onClick={() => setCart(current => current.filter((\_, i) => i !== index))}\
&#x20;                       aria-label="Удалить товар из корзины"\
&#x20;                     \>\
&#x20;                       \<X size={18} />\
&#x20;                     \</button>\
&#x20;                   \</div>\
&#x20;                 )\
&#x20;               })}\
&#x20;               \<div className="cart-total">\
&#x20;                 \<span>Итого:\</span>\
&#x20;                 \<strong>{cartTotal.toFixed(2)} ₽\</strong>\
&#x20;               \</div>\
&#x20;             \</div>\
&#x20;           )}\
&#x20;         \</section>\
&#x20;       ) : (\
&#x20;         <>\
&#x20;           {activePage === 'Главная' && (\
&#x20;             \<section className="hero">\
&#x20;               \<div className="hero-content">\
&#x20;                 \<span className="hero-label">\
&#x20;                   Находи лучшие цены на продукты в Макси.\
&#x20;                   Сравнивай стоимость и планируй покупки\
&#x20;                 \</span>\
&#x20;                 \<h1>\
&#x20;                   \<span>Тунец филе в масле Щедрая бухта 185г.\</span>\
&#x20;                 \</h1>\
&#x20;                 \<p>\
&#x20;                   Макси, Урицкого 45.\
&#x20;                 \</p>\
&#x20;                 \<button\
&#x20;                   className="hero-button"\
&#x20;                   onClick={() => changePage('Выгодные предложения')}\
&#x20;                 \>\
&#x20;                   Подробнее \<ArrowRight size={18} />\
&#x20;                 \</button>\
&#x20;               \</div>\
\
&#x20;               \<div className="hero-product">\
&#x20;                 \<div className="hero-product-glow">\</div>\
&#x20;                 \<span className="hero-product-emoji">{featuredProduct.emoji}\</span>\
&#x20;                 \<div className="hero-sticker">\
&#x20;                   \<span>Цена за {featuredProduct.comparison_unit}\</span>\
&#x20;                   \<strong>{featuredProduct.price_per_unit.toFixed(2)} ₽\</strong>\
&#x20;                 \</div>\
&#x20;               \</div>\
&#x20;             \</section>\
&#x20;           )}\
\
&#x20;           \<section className="content-section">\
&#x20;             \<div className="section-heading">\
&#x20;               \<div>\
&#x20;                 \<span className="eyebrow">\
&#x20;                   {activePage === 'Выгодные предложения'\
&#x20;                     ? 'ЛУЧШИЕ ЦЕНЫ'\
&#x20;                     : activePage === 'Каталог'\
&#x20;                       ? 'ВСЕ ТОВАРЫ'\
&#x20;                       : 'ВЫБИРАЙ И ПОКУПАЙ'}\
&#x20;                 \</span>\
&#x20;                 \<h2>\
&#x20;                   {activePage === 'Выгодные предложения'\
&#x20;                     ? 'Выгодные предложения'\
&#x20;                     : activePage === 'Каталог'\
&#x20;                       ? 'Каталог товаров'\
&#x20;                       : 'Популярные предложения'}\
&#x20;                 \</h2>\
&#x20;                 \<p>Выбирай категорию и сравнивай стоимость товаров за единицу\</p>\
&#x20;               \</div>\
&#x20;               \<button\
&#x20;                 className="text-button"\
&#x20;                 onClick={() => changePage('Каталог')}\
&#x20;               \>\
&#x20;                 Весь каталог \<ChevronRight size={18} />\
&#x20;               \</button>\
&#x20;             \</div>\
\
&#x20;             \<div className="category-list">\
&#x20;               {categories.map(category => (\
&#x20;                 \<button\
&#x20;                   key={category}\
&#x20;                   className={activeCategory === category ? 'category-active' : ''}\
&#x20;                   onClick={() => {\
&#x20;                     setActiveCategory(category)\
&#x20;                     if (activePage === 'Главная') setActivePage('Каталог')\
&#x20;                   }}\
&#x20;                 \>\
&#x20;                   {category}\
&#x20;                 \</button>\
&#x20;               ))}\
&#x20;             \</div>\
\
&#x20;             \<div className="catalog-toolbar">\
&#x20;               \<div className="results-info">\
&#x20;                 \<span>Найдено товаров: \<strong>{displayedProducts.length}\</strong>\</span>\
&#x20;                 {search && \<span>Поиск: «{search}»\</span>}\
&#x20;               \</div>\
\
&#x20;               \<label className="sort-select">\
&#x20;                 \<SlidersHorizontal size={16} />\
&#x20;                 \<span>Сортировка:\</span>\
&#x20;                 \<select\
&#x20;                   value={sortBy}\
&#x20;                   onChange={e => setSortBy(e.target.value)}\
&#x20;                   aria-label="Сортировка товаров"\
&#x20;                 \>\
&#x20;                   \<option value="unit">По цене за единицу\</option>\
&#x20;                   \<option value="price">Сначала дешевле\</option>\
&#x20;                   \<option value="name">По названию\</option>\
&#x20;                 \</select>\
&#x20;                 \<ChevronDown size={15} />\
&#x20;               \</label>\
&#x20;             \</div>\
\
&#x20;             \<div className="product-grid">\
&#x20;               {displayedProducts.map(product => (\
&#x20;                 \<article className="product-card" key={product.id}>\
&#x20;                   \<div\
&#x20;                     className="product-image"\
&#x20;                     style={{ backgroundColor: product.color }}\
&#x20;                   \>\
&#x20;                     {product.discount && (\
&#x20;                       \<span className="discount-badge">−{product.discount}%\</span>\
&#x20;                     )}\
&#x20;                     \<button\
&#x20;                       className={\`favorite-button ${favorites.includes(product.id) ? 'favorite-active' : ''}\`}\
&#x20;                       onClick={() => toggleFavorite(product.id)}\
&#x20;                       aria-label="Добавить в избранное"\
&#x20;                     \>\
&#x20;                       \<Heart\
&#x20;                         size={19}\
&#x20;                         fill={favorites.includes(product.id) ? 'currentColor' : 'none'}\
&#x20;                       />\
&#x20;                     \</button>\
&#x20;                     \<span className="product-emoji">{product.emoji}\</span>\
&#x20;                   \</div>\
\
&#x20;                   \<div className="product-details">\
&#x20;                     \<span className="product-category">{product.category}\</span>\
&#x20;                     \<h3>{product.product}\</h3>\
\
&#x20;                     \<div className="unit-price">\
&#x20;                       \<span>Цена за {product.comparison_unit}\</span>\
&#x20;                       \<strong>{product.price_per_unit.toFixed(2)} ₽\</strong>\
&#x20;                     \</div>\
\
&#x20;                     \<div className="product-bottom">\
&#x20;                       \<div className="product-price">\
&#x20;                         \<strong>{product.price.toFixed(2)} ₽\</strong>\
&#x20;                         \<span>{product.price_type}\</span>\
&#x20;                       \</div>\
&#x20;                       \<button\
&#x20;                         className="add-button"\
&#x20;                         onClick={() => addToCart(product.id)}\
&#x20;                         aria-label="Добавить в корзину"\
&#x20;                       \>\
&#x20;                         \<ShoppingCart size={19} />\
&#x20;                       \</button>\
&#x20;                     \</div>\
&#x20;                   \</div>\
&#x20;                 \</article>\
&#x20;               ))}\
&#x20;             \</div>\
\
&#x20;             {displayedProducts.length === 0 && (\
&#x20;               \<div className="empty-state">\
&#x20;                 \<Package size={42} />\
&#x20;                 \<h2>Товары не найдены\</h2>\
&#x20;                 \<p>Попробуйте изменить поисковый запрос или категорию.\</p>\
&#x20;                 \<button\
&#x20;                   className="primary-button"\
&#x20;                   onClick={() => {\
&#x20;                     setSearch('')\
&#x20;                     setActiveCategory('Все товары')\
&#x20;                   }}\
&#x20;                 \>\
&#x20;                   Сбросить фильтры\
&#x20;                 \</button>\
&#x20;               \</div>\
&#x20;             )}\
&#x20;           \</section>\
&#x20;         \</>\
&#x20;       )}\
&#x20;     \</main>\
\
&#x20;     \<footer className="footer">\
&#x20;       \<div className="footer-inner">\
&#x20;         \<div className="footer-logo">\
&#x20;           \<span className="logo-icon">P\</span>\
&#x20;           \<strong>Прайсми\</strong>\
&#x20;         \</div>\
&#x20;         \<span>Сравнивай цены. Покупай с умом.\</span>\
&#x20;         \<span>© 2027 Прайсми — выгодные покупки\</span>\
&#x20;       \</div>\
&#x20;     \</footer>\
&#x20;   \</div>\
&#x20; )\
}\
\
export default App\

1. У тебя идет слева текст "КАТАЛОГ ТОВАРОВ
   Сравнивайте стоимость товаров и выбирайте выгодные предложения", потом кнопка "все категории", ниже поиск, еще ниже слева "Найдено: 1Магазин: Макси — Архангельск  ", а справа сортировка. Нужно немного переписать данную часть: 1. 