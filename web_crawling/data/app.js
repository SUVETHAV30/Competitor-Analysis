import React from "react";
import ReactECharts from "echarts-for-react";

const App = () => {
  const data = {
    name: "Bioré Skincare Products & Brand Overview",
    children: [
      {
        name: "Product Segmentation (Step By)",
        children: [
          {
            name: "Product Line & Ingredient",
            children: [
              { name: "UV Aqua Rich" },
              { name: "Pore Strips" },
              { name: "Rose Quartz Line" },
              { name: "Charcoal Line" },
              { name: "Witch Hazel Line" },
              { name: "Blue Agave & Baking Soda Line" },
              { name: "Anti-Blemish Line" },
              { name: "Hydrate & Glow" },
            ],
          },
          {
            name: "Product Type",
            children: [
              { name: "Blackheads" },
              { name: "Clogged Pores" },
              { name: "Large Pores" },
              { name: "Oily Skin" },
              { name: "Blemishes" },
              { name: "Acne" },
              { name: "Combination Skin" },
              { name: "Dry, Sensitive Skin" },
              { name: "Sun Protection" },
              { name: "Oil Control" },
              { name: "Purify & Reset" },
              { name: "Balancing" },
            ],
          },
        ],
      },
      {
        name: "Product Functionality & Focus",
        children: [
          { name: "Deep Cleansing (Dirt, Oil, Blackheads)" },
          { name: "Pore Care" },
          { name: "Fight Impurities / Clear the Problem" },
        ],
      },
      {
        name: "Featured Product Examples",
        children: [
          { name: "Hydrate & Glow Gentle Cleanser" },
          { name: "Oil Control Charcoal Nose Pore Strips" },
          { name: "Witch Hazel Deep Cleansing Pore Strips" },
          { name: "Combo Deep Cleansing Nose + Face Pore Strips" },
          { name: "Hydrate & Glow AHA Exfoliator" },
          { name: "Spot Control Invisible Liquid Patch" },
          { name: "Watery Essence UVA UVB SPF 50" },
        ],
      },
      {
        name: "Brand Commitments & Info",
        children: [
          { name: "About Bioré" },
          { name: "Sustainability" },
          { name: "Transparency" },
          { name: "Social Impact" },
        ],
      },
      {
        name: "E-commerce & Metrics",
        children: [
          { name: "Total Product Count (296)" },
          { name: "Total Categories (25)" },
          { name: "Best Sellers Collection" },
          { name: "Last Chance Items" },
          { name: "Men’s Line" },
        ],
      },
    ],
  };

  const option = {
    backgroundColor: "#0e1117",
    tooltip: { trigger: "item", triggerOn: "mousemove" },
    series: [
      {
        type: "tree",
        data: [data],
        top: "2%",
        left: "10%",
        bottom: "2%",
        right: "25%",
        symbol: "rect",
        symbolSize: [160, 26],
        orient: "LR",
        expandAndCollapse: true,
        label: {
          position: "left",
          verticalAlign: "middle",
          align: "right",
          color: "#e2e8f0",
          fontSize: 12,
        },
        leaves: {
          label: {
            position: "right",
            verticalAlign: "middle",
            align: "left",
            color: "#e2e8f0",
          },
        },
        lineStyle: {
          color: "#64748b",
          width: 1.5,
          curveness: 0.5,
        },
        itemStyle: {
          color: "#1f2937",
          borderColor: "#3b82f6",
          borderWidth: 1.2,
        },
        initialTreeDepth: -1,
        animationDurationUpdate: 750,
      },
    ],
  };

  return (
    <div style={{ width: "100vw", height: "100vh" }}>
      <ReactECharts option={option} style={{ width: "100%", height: "100%" }} />
    </div>
  );
};

export default App;
