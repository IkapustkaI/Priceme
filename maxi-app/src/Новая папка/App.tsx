
import { useState } from 'react'
import {
  Search, ShoppingCart, Menu, X, ChevronRight,
  Heart, ArrowRight, Tag, Package, Home, Grid3X3
} from 'lucide-react'
import './App.css'

type Product = {
  id: number
  product: string
  category: string
  price: number
  price_per_unit: number
  price_type: string
  comparison_unit: string
  emoji: string
  color: string
  discount?: number
}

const products: Product[] = [
  {
    id: 1,
    product: 'Тунец филе в масле Щедрая бухта 185г',
    category: 'Рыбные консервы',
    price: 169.99,
    price_per_unit: 91.89,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🐟',
    color: '#e5f1ed',
    discount: 19
  },
  {
    id: 2,
    product: 'Свинина тушеная Сытый боярин 338г',
    category: 'Мясные консервы',
    price: 149.99,
    price_per_unit: 44.37,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🥫',
    color: '#f5e9df',
    discount: 15
  },
  {
    id: 3,
    product: 'Макароны из твердых сортов пшеницы',
    category: 'Макаронные изделия',
    price: 79.99,
    price_per_unit: 16.00,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🍝',
    color: '#f7eedc'
  },
  {
    id: 4,
    product: 'Молоко питьевое 3,2%',
    category: 'Молочные продукты',
    price: 89.99,
    price_per_unit: 89.99,
    price_type: 'за шт.',
    comparison_unit: '1 л',
    emoji: '🥛',
    color: '#e8eef8'
  },
  {
    id: 5,
    product: 'Рис длиннозерный 900г',
    category: 'Крупы',
    price: 99.99,
    price_per_unit: 11.11,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🍚',
    color: '#f1eee3'
  },
  {
    id: 6,
    product: 'Масло подсолнечное 1 л',
    category: 'Масла',
    price: 129.99,
    price_per_unit: 129.99,
    price_type: 'за шт.',
    comparison_unit: '1 л',
    emoji: '🫒',
    color: '#f3edda'
  }
]

const categories = [
  'Все товары',
  'Молочные продукты',
  'Мясные консервы',
  'Рыбные консервы',
  'Макаронные изделия',
  'Крупы',
  'Масла'
]

function App() {
  const [search, setSearch] = useState('')
  const [activePage, setActivePage] = useState('Главная')
  const [activeCategory, setActiveCategory] = useState('Все товары')
  const [cart, setCart] = useState<number[]>([])
  const [favorites, setFavorites] = useState<number[]>([])
  const [mobileMenu, setMobileMenu] = useState(false)

  const filteredProducts = products.filter(product => {
    const matchesSearch = product.product
      .toLowerCase()
      .includes(search.toLowerCase())

    const matchesCategory =
      activeCategory === 'Все товары' ||
      product.category === activeCategory

    return matchesSearch && matchesCategory
  })

  const displayedProducts =
    activePage === 'Выгодные предложения'
      ? [...filteredProducts].sort(
          (a, b) => a.price_per_unit - b.price_per_unit
        )
      : filteredProducts

  const addToCart = (id: number) => {
    setCart(current => [...current, id])
  }

  const toggleFavorite = (id: number) => {
    setFavorites(current =>
      current.includes(id)
        ? current.filter(item => item !== id)
        : [...current, id]
    )
  }

  const changePage = (page: string) => {
    setActivePage(page)
    setActiveCategory('Все товары')
    setSearch('')
    setMobileMenu(false)
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-inner">
          <button
            className="mobile-menu-button"
            onClick={() => setMobileMenu(!mobileMenu)}
            aria-label="Открыть меню"
          >
            {mobileMenu ? <X /> : <Menu />}
          </button>

          <button className="logo" onClick={() => changePage('Главная')}>
            <span className="logo-icon">P</span>
            <span className="logo-text">
              <strong>Прайсми</strong>
              <small>выгодные покупки</small>
            </span>
          </button>

          <div className="search-box">
            <Search size={19} />
            <input
              type="text"
              placeholder="Найти товар..."
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
            {search && (
              <button onClick={() => setSearch('')} aria-label="Очистить поиск">
                <X size={17} />
              </button>
            )}
          </div>

          <button className="cart-button" onClick={() => changePage('Корзина')}>
            <ShoppingCart size={21} />
            <span>Корзина</span>
            {cart.length > 0 && <b>{cart.length}</b>}
          </button>
        </div>

        <nav className={`navigation ${mobileMenu ? 'navigation-open' : ''}`}>
          <div className="navigation-inner">
            {[
              { name: 'Главная', icon: <Home size={17} /> },
              { name: 'Каталог', icon: <Grid3X3 size={17} /> },
              { name: 'Выгодные предложения', icon: <Tag size={17} /> }
            ].map(item => (
              <button
                key={item.name}
                className={activePage === item.name ? 'nav-active' : ''}
                onClick={() => changePage(item.name)}
              >
                {item.icon}
                {item.name}
              </button>
            ))}
          </div>
        </nav>
      </header>

      <main className="main">
        {activePage === 'Корзина' ? (
          <section className="content-section">
            <div className="section-heading">
              <div>
                <span className="eyebrow">ВАШИ ПОКУПКИ</span>
                <h1>Корзина</h1>
              </div>
            </div>

            {cart.length === 0 ? (
              <div className="empty-state">
                <ShoppingCart size={45} />
                <h2>Корзина пока пуста</h2>
                <p>Добавьте товары из каталога, чтобы составить список покупок.</p>
                <button className="primary-button" onClick={() => changePage('Каталог')}>
                  Перейти в каталог <ArrowRight size={17} />
                </button>
              </div>
            ) : (
              <div className="cart-list">
                {cart.map((id, index) => {
                  const product = products.find(p => p.id === id)!
                  return (
                    <div className="cart-row" key={`${id}-${index}`}>
                      <span className="cart-emoji">{product.emoji}</span>
                      <div className="cart-info">
                        <strong>{product.product}</strong>
                        <span>{product.price.toFixed(2)} ₽</span>
                      </div>
                      <button
                        className="remove-button"
                        onClick={() => setCart(current => current.filter((_, i) => i !== index))}
                      >
                        <X size={18} />
                      </button>
                    </div>
                  )
                })}
                <div className="cart-total">
                  <span>Итого:</span>
                  <strong>
                    {cart.reduce((sum, id) => sum + products.find(p => p.id === id)!.price, 0).toFixed(2)} ₽
                  </strong>
                </div>
              </div>
            )}
          </section>
        ) : (
          <>
            {activePage === 'Главная' && (
              <section className="hero">
                <div className="hero-content">
                  <span className="hero-label">
                    <Tag size={15} /> УМНЫЕ ПОКУПКИ
                  </span>
                  <h1>
                    Покупай выгодно.<br />
                    <span>Экономь больше.</span>
                  </h1>
                  <p>
                    Находи лучшие цены на продукты в Макси.
                    Сравнивай стоимость и планируй покупки с умом.
                  </p>
                  <button
                    className="hero-button"
                    onClick={() => changePage('Выгодные предложения')}
                  >
                    Смотреть предложения <ArrowRight size={18} />
                  </button>
                </div>
                <div className="hero-illustration">
                  <div className="hero-circle"></div>
                  <span className="hero-food food-one">🥑</span>
                  <span className="hero-food food-two">🍅</span>
                  <span className="hero-food food-three">🥕</span>
                  <span className="hero-food food-four">🥦</span>
                  <div className="hero-sticker">
                    <strong>−20%</strong>
                    <span>выгоднее</span>
                  </div>
                </div>
              </section>
            )}

            <section className="content-section">
              <div className="section-heading">
                <div>
                  <span className="eyebrow">
                    {activePage === 'Выгодные предложения' ? 'ЛУЧШИЕ ЦЕНЫ' : 'ВЫБИРАЙ И ПОКУПАЙ'}
                  </span>
                  <h2>
                    {activePage === 'Выгодные предложения'
                      ? 'Выгодные предложения'
                      : activePage === 'Каталог'
                        ? 'Каталог товаров'
                        : 'Популярные предложения'}
                  </h2>
                  <p>Сравнивай цены и выбирай самые выгодные товары</p>
                </div>
                <button
                  className="text-button"
                  onClick={() => changePage('Каталог')}
                >
                  Весь каталог <ChevronRight size={18} />
                </button>
              </div>

              <div className="category-list">
                {categories.map(category => (
                  <button
                    key={category}
                    className={activeCategory === category ? 'category-active' : ''}
                    onClick={() => {
                      setActiveCategory(category)
                      if (activePage === 'Главная') setActivePage('Каталог')
                    }}
                  >
                    {category}
                  </button>
                ))}
              </div>

              <div className="results-info">
                <span>Найдено товаров: <strong>{displayedProducts.length}</strong></span>
                {search && <span>Поиск: «{search}»</span>}
              </div>

              <div className="product-grid">
                {displayedProducts.map(product => (
                  <article className="product-card" key={product.id}>
                    <div
                      className="product-image"
                      style={{ backgroundColor: product.color }}
                    >
                      {product.discount && (
                        <span className="discount-badge">−{product.discount}%</span>
                      )}
                      <button
                        className={`favorite-button ${favorites.includes(product.id) ? 'favorite-active' : ''}`}
                        onClick={() => toggleFavorite(product.id)}
                        aria-label="Добавить в избранное"
                      >
                        <Heart size={19} fill={favorites.includes(product.id) ? 'currentColor' : 'none'} />
                      </button>
                      <span className="product-emoji">{product.emoji}</span>
                    </div>

                    <div className="product-details">
                      <span className="product-category">{product.category}</span>
                      <h3>{product.product}</h3>

                      <div className="unit-price">
                        <span>Цена за {product.comparison_unit}</span>
                        <strong>{product.price_per_unit.toFixed(2)} ₽</strong>
                      </div>

                      <div className="product-bottom">
                        <div className="product-price">
                          <strong>{product.price.toFixed(2)} ₽</strong>
                          <span>{product.price_type}</span>
                        </div>
                        <button
                          className="add-button"
                          onClick={() => addToCart(product.id)}
                          aria-label="Добавить в корзину"
                        >
                          <ShoppingCart size={19} />
                        </button>
                      </div>
                    </div>
                  </article>
                ))}
              </div>

              {displayedProducts.length === 0 && (
                <div className="empty-state">
                  <Package size={42} />
                  <h2>Товары не найдены</h2>
                  <p>Попробуйте изменить поисковый запрос или категорию.</p>
                  <button
                    className="primary-button"
                    onClick={() => {
                      setSearch('')
                      setActiveCategory('Все товары')
                    }}
                  >
                    Сбросить фильтры
                  </button>
                </div>
              )}
            </section>
          </>
        )}
      </main>

      <footer className="footer">
        <div className="footer-inner">
          <div className="footer-logo">
            <span className="logo-icon">P</span>
            <strong>Прайсми</strong>
          </div>
          <span>Сравнивай цены. Покупай с умом.</span>
          <span>© 2027 Прайсми — выгодные покупки</span>
        </div>
      </footer>
    </div>
  )
}

export default App
