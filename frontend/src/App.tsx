import React from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Container, CssBaseline, AppBar, Toolbar, Typography, Box, Link as MLink, Tabs, Tab, Button, TextField, Stack, MenuItem, Select, InputLabel, FormControl, Card, CardActionArea, CardContent, CardMedia, Chip, Skeleton, Rating, Avatar, IconButton } from '@mui/material'
import { Link, Route, Routes, useLocation } from 'react-router-dom'
import './App.css'
import MovieIcon from '@mui/icons-material/Movie'
import LocalHospitalIcon from '@mui/icons-material/LocalHospital'
import RestaurantIcon from '@mui/icons-material/Restaurant'
import BookIcon from '@mui/icons-material/Book'
import WhatshotIcon from '@mui/icons-material/Whatshot'
import EmojiEventsIcon from '@mui/icons-material/EmojiEvents'
import LoginIcon from '@mui/icons-material/Login'
import LogoutIcon from '@mui/icons-material/Logout'
import SportsMmaIcon from '@mui/icons-material/SportsMma'

const MEDIA_BASE = 'http://localhost:8000'
function pickCategoryIcon(name?: string) {
  const n = (name || '').toLowerCase()
  if (n.includes('movie')) return <MovieIcon />
  if (n.includes('doctor')) return <LocalHospitalIcon />
  if (n.includes('restaurant')) return <RestaurantIcon />
  if (n.includes('book')) return <BookIcon />
  return <WhatshotIcon />
}

function imageUrlForEntity(e: any): string {
  if (e?.image) {
    if (String(e.image).startsWith('http')) return e.image
    return `${MEDIA_BASE}${e.image}`
  }
  const seed = encodeURIComponent(e?.slug || e?.name || 'entity')
  return `https://picsum.photos/seed/${seed}/600/400`
}

function eloToStars(elo: number): number {
  const clamped = Math.max(800, Math.min(1600, elo))
  return Math.round(((clamped - 800) / 800) * 4 + 1)
}

function useCategories() {
  return useQuery({
    queryKey: ['categories'],
    queryFn: async () => {
      const res = await fetch('/api/categories/')
      if (!res.ok) throw new Error('Failed to load categories')
      return res.json()
    },
  })
}

function Home() {
  const { data, isLoading } = useCategories()
  return (
    <Box>
      <Box sx={{
        p: { xs: 3, md: 6 },
        mb: 4,
        borderRadius: 4,
        background: 'linear-gradient(135deg, #1f2937 0%, #0ea5e9 100%)',
        color: 'white',
        position: 'relative',
        overflow: 'hidden'
      }}>
        <Typography variant="h3" fontWeight={800} gutterBottom>
          GlobalRanker
        </Typography>
        <Typography variant="h6" sx={{ opacity: 0.9, maxWidth: 760 }}>
          Rank anything in the world. Compare entities head‑to‑head and watch ELO scores evolve in real‑time.
        </Typography>
        <Box sx={{ position: 'absolute', right: -40, top: -40, opacity: 0.15 }}>
          <EmojiEventsIcon sx={{ fontSize: 240 }} />
        </Box>
      </Box>

      <Typography variant="h5" sx={{ mb: 2, fontWeight: 700 }}>Explore Categories</Typography>
      <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: 3 }}>
        {isLoading && Array.from({ length: 6 }).map((_, i) => (
          <Card key={i} sx={{ borderRadius: 3 }}>
            <Skeleton variant="rectangular" height={140} />
            <CardContent>
              <Skeleton width="60%" />
              <Skeleton width="90%" />
            </CardContent>
          </Card>
        ))}
        {data?.results?.map((cat: any) => (
          <Card key={cat.id} sx={{ borderRadius: 3, boxShadow: '0 10px 30px rgba(0,0,0,0.08)' }}>
            <CardActionArea component={Link} to={`/category/${cat.slug}`}>
              <Box sx={{ height: 140, background: 'linear-gradient(135deg, #22d3ee, #3b82f6)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white' }}>
                <Avatar sx={{ bgcolor: 'rgba(255,255,255,0.15)', width: 64, height: 64 }}>
                  {pickCategoryIcon(cat.name)}
                </Avatar>
              </Box>
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: 700 }}>{cat.name}</Typography>
                <Typography variant="body2" color="text.secondary">{cat.description}</Typography>
              </CardContent>
            </CardActionArea>
          </Card>
        ))}
      </Box>
    </Box>
  )
}

function CategoryEntities() {
  const loc = useLocation()
  const slug = loc.pathname.split('/').pop()
  const [locationFilter, setLocationFilter] = React.useState('')
  const { data, refetch, isFetching, isLoading } = useQuery({
    queryKey: ['entities', slug, locationFilter],
    queryFn: async () => {
      const params = new URLSearchParams({ category: String(slug || '') })
      if (locationFilter) params.set('location', locationFilter)
      const res = await fetch(`/api/entities/?${params.toString()}`)
      if (!res.ok) throw new Error('Failed to load entities')
      return res.json()
    }
  })
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 2 }}>Ranking</Typography>
      <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
        <TextField label="Filter by location" value={locationFilter} onChange={(e) => setLocationFilter(e.target.value)} size="small" />
        <Button variant="outlined" onClick={() => refetch()} disabled={isFetching}>Apply</Button>
        <Button onClick={() => { setLocationFilter(''); refetch() }}>Reset</Button>
      </Box>
      <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: 3 }}>
        {isLoading && Array.from({ length: 8 }).map((_, i) => (
          <Card key={i} sx={{ borderRadius: 3 }}>
            <Skeleton variant="rectangular" height={180} />
            <CardContent>
              <Skeleton width="70%" />
              <Skeleton width="40%" />
            </CardContent>
          </Card>
        ))}
        {data?.results?.map((e: any) => (
          <Card key={e.id} sx={{ borderRadius: 3, overflow: 'hidden', boxShadow: '0 10px 30px rgba(0,0,0,0.08)' }}>
            <CardMedia component="img" height="180" image={imageUrlForEntity(e)} alt={e.name} />
            <CardContent>
              <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                <Typography variant="h6" sx={{ fontWeight: 700 }}>{e.name}</Typography>
                <Chip size="small" icon={<EmojiEventsIcon />} label={`ELO ${Math.round(e.elo_rating)}`} />
              </Stack>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>{e.location || e.category?.name}</Typography>
              <Rating value={eloToStars(e.elo_rating)} readOnly />
            </CardContent>
          </Card>
        ))}
      </Box>
    </Box>
  )
}

function AuthPage() {
  const [username, setUsername] = React.useState('')
  const [password, setPassword] = React.useState('')
  const login = async () => {
    const res = await fetch('/api/accounts/token/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username, password }) })
    if (res.ok) {
      const data = await res.json()
      localStorage.setItem('access', data.access)
      localStorage.setItem('refresh', data.refresh)
      window.location.href = '/'
    }
  }
  const register = async () => {
    await fetch('/api/accounts/register/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ username, password }) })
    await login()
  }
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 2, fontWeight: 800 }}>Sign in</Typography>
      <Stack spacing={2} sx={{ maxWidth: 360 }}>
        <TextField label="Username" value={username} onChange={(e) => setUsername(e.target.value)} fullWidth />
        <TextField label="Password" value={password} onChange={(e) => setPassword(e.target.value)} type="password" fullWidth />
        <Button variant="contained" onClick={login}>Login</Button>
        <Button onClick={register}>Register</Button>
      </Stack>
    </Box>
  )
}

function DuelPage() {
  const qc = useQueryClient()
  const { data: categories } = useCategories()
  const [category, setCategory] = React.useState<string>('')
  const { data, refetch, isFetching } = useQuery({
    queryKey: ['duel', category],
    queryFn: async () => {
      const res = await fetch(`/api/duel/${category ? `?category=${category}` : ''}`)
      if (!res.ok) throw new Error('Failed to load duel')
      return res.json()
    }
  })
  const pair = data?.pair ?? []
  const submit = useMutation({
    mutationFn: async ({ winner_id, loser_id }: { winner_id: number, loser_id: number }) => {
      const res = await fetch('/api/duel/submit/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ winner_id, loser_id })
      })
      if (!res.ok) throw new Error('Failed to submit duel')
      return res.json()
    },
    onSuccess: async () => {
      await qc.invalidateQueries({ queryKey: ['duel'] })
      refetch()
    }
  })
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 2, fontWeight: 800, display: 'flex', alignItems: 'center', gap: 1 }}><SportsMmaIcon color="primary"/> Which one is better?</Typography>
      <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
        <FormControl size="small" sx={{ minWidth: 220 }}>
          <InputLabel id="cat-label">Category</InputLabel>
          <Select labelId="cat-label" label="Category" value={category} onChange={(e) => setCategory(e.target.value)}>
            <MenuItem value=""><em>Any</em></MenuItem>
            {categories?.results?.map((c: any) => (
              <MenuItem key={c.id} value={c.slug}>{c.name}</MenuItem>
            ))}
          </Select>
        </FormControl>
        <Button onClick={() => refetch()} disabled={isFetching}>Refresh Pair</Button>
      </Box>
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '1fr 1fr' }, gap: 3 }}>
        {pair.map((e: any, idx: number) => (
          <Card key={e.id} sx={{ position: 'relative', borderRadius: 4, overflow: 'hidden', boxShadow: '0 20px 50px rgba(0,0,0,0.15)' }}>
            <CardMedia component="img" height="280" image={imageUrlForEntity(e)} alt={e.name} />
            <CardContent>
              <Typography variant="h5" sx={{ fontWeight: 800 }}>{e.name}</Typography>
              <Typography variant="body2" color="text.secondary">{e.category.name}</Typography>
              <Stack direction="row" spacing={1} sx={{ mt: 1 }}>
                <Chip icon={<EmojiEventsIcon />} label={`ELO ${Math.round(e.elo_rating)}`} />
              </Stack>
              <Box sx={{ mt: 2 }}>
                <Button size="large" variant="contained" onClick={() => {
                  const other = pair[idx === 0 ? 1 : 0]
                  submit.mutate({ winner_id: e.id, loser_id: other.id })
                }}>Choose</Button>
              </Box>
            </CardContent>
          </Card>
        ))}
      </Box>
      <Box sx={{ mt: 2 }}>
        <MLink component="button" onClick={() => refetch()} disabled={isFetching}>Skip</MLink>
      </Box>
    </Box>
  )
}

function AppShell() {
  const location = useLocation()
  const set = (path: string) => location.pathname.startsWith(path)
  const isAuthed = !!localStorage.getItem('access')
  return (
    <>
      <CssBaseline />
      <AppBar position="sticky" color="transparent" elevation={0} sx={{ backdropFilter: 'blur(8px)' }}>
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1, display: 'flex', alignItems: 'center', gap: 1 }} component={Link} to="/" style={{ textDecoration: 'none', color: 'inherit' }}>
            <EmojiEventsIcon color="primary" /> GlobalRanker
          </Typography>
          <Tabs value={set('/duel') ? '/duel' : set('/category') ? '/category' : '/'} textColor="primary" indicatorColor="primary">
            <Tab label="Home" value="/" component={Link} to="/" />
            <Tab label="Duel" value="/duel" component={Link} to="/duel" />
          </Tabs>
          <Box sx={{ ml: 2 }}>
            {isAuthed ? (
              <IconButton color="primary" onClick={() => { localStorage.removeItem('access'); localStorage.removeItem('refresh'); window.location.reload() }} title="Logout">
                <LogoutIcon />
              </IconButton>
            ) : (
              <IconButton color="primary" component={Link} to="/auth" title="Login">
                <LoginIcon />
              </IconButton>
            )}
          </Box>
        </Toolbar>
      </AppBar>
      <Container sx={{ py: 4 }}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/duel" element={<DuelPage />} />
          <Route path="/auth" element={<AuthPage />} />
          <Route path="/category/:slug" element={<CategoryEntities />} />
        </Routes>
      </Container>
    </>
  )
}

export default function App() {
  return <AppShell />
}
