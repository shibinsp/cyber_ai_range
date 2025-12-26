import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Trophy,
  Target,
  Star,
  ChevronRight,
  BookOpen,
  Code,
  Shield,
  Zap,
  Award,
  Users,
  Play,
  Loader2,
  Flag,
  Lock,
  Unlock,
  CheckCircle,
  XCircle,
} from 'lucide-react'
import { GlassCard, GlassCardHeader, GlassCardTitle } from '@/components/common/GlassCard'
import { NeonButton } from '@/components/common/NeonButton'
import { cn } from '@/utils/cn'
import { trainingApi } from '@/services/api'

interface CTFChallenge {
  id: string
  title: string
  description: string
  category: string
  difficulty: string
  points: number
  solves: number
  solved: boolean
  hints_available: number
  hints_unlocked: number
}

interface LeaderboardEntry {
  rank: number
  user_id: string
  username: string
  total_points: number
  challenges_solved: number
}

interface UserStats {
  total_points: number
  challenges_solved: number
  rank: number
  hints_used: number
  by_category: Record<string, number>
}

interface AttackScenario {
  id: string
  name: string
  description: string
  difficulty: string
  attack_type: string
  duration_minutes: number
  mitre_techniques: string[]
  learning_objectives: string[]
}

const categoryIcons: Record<string, typeof Code> = {
  web: Code,
  crypto: Lock,
  forensics: Shield,
  network: Zap,
  reverse: Target,
  misc: Star,
  pwn: Flag,
}

export function TrainingPage() {
  const [activeTab, setActiveTab] = useState<'ctf' | 'simulations'>('ctf')
  const [challenges, setChallenges] = useState<CTFChallenge[]>([])
  const [scenarios, setScenarios] = useState<AttackScenario[]>([])
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([])
  const [userStats, setUserStats] = useState<UserStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [selectedCategory, setSelectedCategory] = useState<string>('all')
  const [selectedChallenge, setSelectedChallenge] = useState<CTFChallenge | null>(null)
  const [flagInput, setFlagInput] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [submitResult, setSubmitResult] = useState<{ correct: boolean; message: string } | null>(null)

  useEffect(() => {
    loadData()
  }, [activeTab, selectedCategory])

  const loadData = async () => {
    setLoading(true)
    try {
      if (activeTab === 'ctf') {
        const [challengesRes, leaderboardRes, userStatsRes] = await Promise.all([
          trainingApi.getChallenges(
            selectedCategory !== 'all' ? selectedCategory : undefined
          ),
          trainingApi.getLeaderboard(10),
          trainingApi.getUserCTFStats(),
        ])
        setChallenges(challengesRes.data)
        setLeaderboard(leaderboardRes.data)
        setUserStats(userStatsRes.data)
      } else {
        const scenariosRes = await trainingApi.getScenarios()
        setScenarios(scenariosRes.data)
      }
    } catch (error) {
      console.error('Failed to load training data:', error)
    } finally {
      setLoading(false)
    }
  }

  const submitFlag = async () => {
    if (!selectedChallenge || !flagInput.trim()) return

    setSubmitting(true)
    setSubmitResult(null)
    try {
      const res = await trainingApi.submitFlag(selectedChallenge.id, flagInput)
      setSubmitResult(res.data)
      if (res.data.correct) {
        // Refresh data on correct submission
        loadData()
      }
    } catch (error) {
      setSubmitResult({ correct: false, message: 'Failed to submit flag' })
    } finally {
      setSubmitting(false)
    }
  }

  const startSimulation = async (scenarioId: string) => {
    try {
      await trainingApi.startSimulation(scenarioId)
      // Could navigate to simulation page or show modal
    } catch (error) {
      console.error('Failed to start simulation:', error)
    }
  }

  const categories = ['all', 'web', 'crypto', 'forensics', 'network', 'reverse', 'misc', 'pwn']

  const filteredChallenges = challenges.filter(
    c => selectedCategory === 'all' || c.category.toLowerCase() === selectedCategory
  )

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-bold text-white">
            Training Center
          </h1>
          <p className="text-white/60 mt-1">
            Enhance your security skills with hands-on training
          </p>
        </div>
        {userStats && (
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-4 py-2 rounded-xl bg-cyber-purple/10 border border-cyber-purple/30">
              <Trophy className="w-5 h-5 text-cyber-purple" />
              <span className="font-bold text-cyber-purple">{userStats.total_points}</span>
              <span className="text-white/60 text-sm">points</span>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 rounded-xl bg-cyber-cyan/10 border border-cyber-cyan/30">
              <Flag className="w-5 h-5 text-cyber-cyan" />
              <span className="font-bold text-cyber-cyan">{userStats.challenges_solved}</span>
              <span className="text-white/60 text-sm">solved</span>
            </div>
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="flex gap-2">
        <button
          onClick={() => setActiveTab('ctf')}
          className={cn(
            'px-4 py-2 rounded-lg font-medium transition-all',
            activeTab === 'ctf'
              ? 'bg-cyber-purple/10 text-cyber-purple border border-cyber-purple/30'
              : 'text-white/60 hover:text-white hover:bg-white/5'
          )}
        >
          <div className="flex items-center gap-2">
            <Trophy className="w-4 h-4" />
            CTF Arena
          </div>
        </button>
        <button
          onClick={() => setActiveTab('simulations')}
          className={cn(
            'px-4 py-2 rounded-lg font-medium transition-all',
            activeTab === 'simulations'
              ? 'bg-cyber-cyan/10 text-cyber-cyan border border-cyber-cyan/30'
              : 'text-white/60 hover:text-white hover:bg-white/5'
          )}
        >
          <div className="flex items-center gap-2">
            <Target className="w-4 h-4" />
            Attack Simulations
          </div>
        </button>
      </div>

      {activeTab === 'ctf' ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* CTF Challenges */}
          <div className="lg:col-span-2 space-y-4">
            {/* Category Filter */}
            <GlassCard padding="none">
              <div className="p-4 border-b border-white/10">
                <div className="flex items-center gap-2 flex-wrap">
                  {categories.map((cat) => (
                    <button
                      key={cat}
                      onClick={() => setSelectedCategory(cat)}
                      className={cn(
                        'px-3 py-1 rounded-lg text-sm transition-colors capitalize',
                        selectedCategory === cat
                          ? 'bg-cyber-purple/10 text-cyber-purple'
                          : 'text-white/60 hover:text-white hover:bg-white/5'
                      )}
                    >
                      {cat}
                    </button>
                  ))}
                </div>
              </div>

              {loading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 className="w-8 h-8 text-cyber-purple animate-spin" />
                </div>
              ) : filteredChallenges.length === 0 ? (
                <div className="flex flex-col items-center justify-center py-12 text-white/40">
                  <Flag className="w-12 h-12 mb-3 opacity-50" />
                  <p>No challenges found</p>
                </div>
              ) : (
                <div className="divide-y divide-white/5">
                  {filteredChallenges.map((challenge, index) => {
                    const CategoryIcon = categoryIcons[challenge.category.toLowerCase()] || Flag
                    return (
                      <motion.div
                        key={challenge.id}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        transition={{ delay: index * 0.05 }}
                        className={cn(
                          'p-4 hover:bg-white/5 transition-colors cursor-pointer group',
                          challenge.solved && 'bg-cyber-green/5'
                        )}
                        onClick={() => {
                          setSelectedChallenge(challenge)
                          setFlagInput('')
                          setSubmitResult(null)
                        }}
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-3">
                            <div className={cn(
                              'p-2 rounded-lg',
                              challenge.solved ? 'bg-cyber-green/10' : 'bg-cyber-purple/10'
                            )}>
                              {challenge.solved ? (
                                <CheckCircle className="w-5 h-5 text-cyber-green" />
                              ) : (
                                <CategoryIcon className="w-5 h-5 text-cyber-purple" />
                              )}
                            </div>
                            <div>
                              <div className="flex items-center gap-3 mb-1">
                                <h4 className="font-medium text-white">{challenge.title}</h4>
                                <span className={cn(
                                  'px-2 py-0.5 text-xs rounded-full',
                                  challenge.difficulty === 'easy' && 'bg-cyber-green/10 text-cyber-green',
                                  challenge.difficulty === 'medium' && 'bg-status-medium/10 text-status-medium',
                                  challenge.difficulty === 'hard' && 'bg-status-high/10 text-status-high',
                                  challenge.difficulty === 'expert' && 'bg-status-critical/10 text-status-critical'
                                )}>
                                  {challenge.difficulty}
                                </span>
                              </div>
                              <div className="flex items-center gap-4 text-xs text-white/40">
                                <span className="capitalize">{challenge.category}</span>
                                <span className="flex items-center gap-1">
                                  <Users className="w-3 h-3" />
                                  {challenge.solves} solves
                                </span>
                                {challenge.hints_available > 0 && (
                                  <span className="flex items-center gap-1">
                                    <Unlock className="w-3 h-3" />
                                    {challenge.hints_unlocked}/{challenge.hints_available} hints
                                  </span>
                                )}
                              </div>
                            </div>
                          </div>
                          <div className="flex items-center gap-3">
                            <span className="text-lg font-bold text-cyber-purple">{challenge.points}</span>
                            <span className="text-xs text-white/40">pts</span>
                            <ChevronRight className="w-5 h-5 text-white/40 group-hover:text-white transition-colors" />
                          </div>
                        </div>
                      </motion.div>
                    )
                  })}
                </div>
              )}
            </GlassCard>
          </div>

          {/* Leaderboard & Stats */}
          <div className="space-y-4">
            <GlassCard>
              <GlassCardHeader>
                <GlassCardTitle>
                  <div className="flex items-center gap-2">
                    <Trophy className="w-5 h-5 text-status-medium" />
                    Leaderboard
                  </div>
                </GlassCardTitle>
              </GlassCardHeader>
              {loading ? (
                <div className="flex items-center justify-center py-8">
                  <Loader2 className="w-6 h-6 text-cyber-purple animate-spin" />
                </div>
              ) : (
                <div className="space-y-3">
                  {leaderboard.map((player, index) => (
                    <div
                      key={player.user_id}
                      className={cn(
                        'flex items-center gap-3 p-3 rounded-lg',
                        index === 0 && 'bg-status-medium/10 border border-status-medium/30',
                        index === 1 && 'bg-white/5',
                        index === 2 && 'bg-cyber-orange/5'
                      )}
                    >
                      <span className={cn(
                        'w-6 h-6 flex items-center justify-center rounded-full text-sm font-bold',
                        index === 0 && 'bg-status-medium text-black',
                        index === 1 && 'bg-gray-400 text-black',
                        index === 2 && 'bg-cyber-orange text-black',
                        index > 2 && 'bg-white/10 text-white/60'
                      )}>
                        {player.rank}
                      </span>
                      <div className="flex-1">
                        <p className="font-medium text-white">{player.username}</p>
                        <p className="text-xs text-white/40">{player.challenges_solved} challenges</p>
                      </div>
                      <p className="font-bold text-cyber-purple">{player.total_points.toLocaleString()}</p>
                    </div>
                  ))}
                </div>
              )}
            </GlassCard>

            {userStats && (
              <GlassCard>
                <GlassCardHeader>
                  <GlassCardTitle>
                    <div className="flex items-center gap-2">
                      <Award className="w-5 h-5 text-cyber-cyan" />
                      Your Stats
                    </div>
                  </GlassCardTitle>
                </GlassCardHeader>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-white/60">Rank</span>
                    <span className="text-white font-bold">#{userStats.rank}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/60">Total Points</span>
                    <span className="text-cyber-purple font-bold">{userStats.total_points}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/60">Challenges Solved</span>
                    <span className="text-cyber-cyan font-bold">{userStats.challenges_solved}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/60">Hints Used</span>
                    <span className="text-white/80">{userStats.hints_used}</span>
                  </div>
                </div>
              </GlassCard>
            )}
          </div>
        </div>
      ) : (
        /* Attack Simulations */
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {loading ? (
            <div className="col-span-full flex items-center justify-center py-12">
              <Loader2 className="w-8 h-8 text-cyber-cyan animate-spin" />
            </div>
          ) : scenarios.length === 0 ? (
            <div className="col-span-full flex flex-col items-center justify-center py-12 text-white/40">
              <Target className="w-12 h-12 mb-3 opacity-50" />
              <p>No attack scenarios available</p>
            </div>
          ) : (
            scenarios.map((scenario, index) => (
              <motion.div
                key={scenario.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <GlassCard hoverable className="h-full flex flex-col">
                  <div className="flex items-center gap-3 mb-4">
                    <div className="p-3 rounded-xl bg-cyber-cyan/10">
                      <Target className="w-6 h-6 text-cyber-cyan" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-white">{scenario.name}</h3>
                      <span className={cn(
                        'px-2 py-0.5 text-xs rounded-full',
                        scenario.difficulty === 'beginner' && 'bg-cyber-green/10 text-cyber-green',
                        scenario.difficulty === 'intermediate' && 'bg-status-medium/10 text-status-medium',
                        scenario.difficulty === 'advanced' && 'bg-status-high/10 text-status-high',
                        scenario.difficulty === 'expert' && 'bg-status-critical/10 text-status-critical'
                      )}>
                        {scenario.difficulty}
                      </span>
                    </div>
                  </div>

                  <p className="text-sm text-white/60 mb-4 flex-1">{scenario.description}</p>

                  <div className="space-y-3">
                    <div className="flex items-center gap-2 text-xs text-white/40">
                      <span className="px-2 py-0.5 bg-white/5 rounded">{scenario.attack_type}</span>
                      <span>{scenario.duration_minutes} min</span>
                    </div>

                    {scenario.mitre_techniques.length > 0 && (
                      <div className="flex flex-wrap gap-1">
                        {scenario.mitre_techniques.slice(0, 3).map((technique) => (
                          <span key={technique} className="px-1.5 py-0.5 text-xs bg-cyber-purple/10 text-cyber-purple rounded">
                            {technique}
                          </span>
                        ))}
                        {scenario.mitre_techniques.length > 3 && (
                          <span className="px-1.5 py-0.5 text-xs bg-white/5 text-white/60 rounded">
                            +{scenario.mitre_techniques.length - 3}
                          </span>
                        )}
                      </div>
                    )}

                    <NeonButton
                      variant="cyan"
                      icon={<Play className="w-4 h-4" />}
                      className="w-full"
                      onClick={() => startSimulation(scenario.id)}
                    >
                      Start Simulation
                    </NeonButton>
                  </div>
                </GlassCard>
              </motion.div>
            ))
          )}
        </div>
      )}

      {/* Challenge Modal */}
      {selectedChallenge && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setSelectedChallenge(null)}>
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-surface-dark border border-white/10 rounded-xl p-6 max-w-lg w-full mx-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-bold text-white">{selectedChallenge.title}</h3>
              <span className="text-lg font-bold text-cyber-purple">{selectedChallenge.points} pts</span>
            </div>

            <p className="text-white/60 mb-4">{selectedChallenge.description}</p>

            <div className="flex items-center gap-3 mb-6 text-sm text-white/40">
              <span className="capitalize px-2 py-0.5 bg-white/5 rounded">{selectedChallenge.category}</span>
              <span className={cn(
                'px-2 py-0.5 rounded',
                selectedChallenge.difficulty === 'easy' && 'bg-cyber-green/10 text-cyber-green',
                selectedChallenge.difficulty === 'medium' && 'bg-status-medium/10 text-status-medium',
                selectedChallenge.difficulty === 'hard' && 'bg-status-high/10 text-status-high',
                selectedChallenge.difficulty === 'expert' && 'bg-status-critical/10 text-status-critical'
              )}>
                {selectedChallenge.difficulty}
              </span>
              <span>{selectedChallenge.solves} solves</span>
            </div>

            {selectedChallenge.solved ? (
              <div className="flex items-center gap-2 p-4 bg-cyber-green/10 border border-cyber-green/30 rounded-lg mb-4">
                <CheckCircle className="w-5 h-5 text-cyber-green" />
                <span className="text-cyber-green font-medium">Challenge Solved!</span>
              </div>
            ) : (
              <div className="space-y-4">
                <div>
                  <label className="text-sm text-white/60 mb-2 block">Submit Flag</label>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={flagInput}
                      onChange={(e) => setFlagInput(e.target.value)}
                      placeholder="FLAG{...}"
                      className="flex-1 px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-white placeholder:text-white/40 focus:outline-none focus:border-cyber-purple/50 font-mono"
                      onKeyDown={(e) => e.key === 'Enter' && submitFlag()}
                    />
                    <NeonButton
                      variant="purple"
                      onClick={submitFlag}
                      disabled={submitting || !flagInput.trim()}
                    >
                      {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Submit'}
                    </NeonButton>
                  </div>
                </div>

                {submitResult && (
                  <div className={cn(
                    'flex items-center gap-2 p-3 rounded-lg',
                    submitResult.correct
                      ? 'bg-cyber-green/10 border border-cyber-green/30'
                      : 'bg-status-critical/10 border border-status-critical/30'
                  )}>
                    {submitResult.correct ? (
                      <CheckCircle className="w-5 h-5 text-cyber-green" />
                    ) : (
                      <XCircle className="w-5 h-5 text-status-critical" />
                    )}
                    <span className={submitResult.correct ? 'text-cyber-green' : 'text-status-critical'}>
                      {submitResult.message}
                    </span>
                  </div>
                )}
              </div>
            )}

            <div className="mt-6 flex justify-end">
              <NeonButton variant="ghost" onClick={() => setSelectedChallenge(null)}>Close</NeonButton>
            </div>
          </motion.div>
        </div>
      )}
    </div>
  )
}
