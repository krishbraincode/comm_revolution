// pages/index.tsx
import type { NextPage } from 'next';
import { CommunicationInterface } from '../components/CommunicationInterface';
import { Layout } from '../components/Layout';

const Home: NextPage = () => {
  return (
    <Layout>
      <CommunicationInterface />
    </Layout>
  );
};

export default Home;
